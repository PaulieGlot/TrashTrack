from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager
import io
import logging
from pathlib import Path
from typing import Any
from uuid import UUID

from bson import ObjectId
from fastapi import Depends, FastAPI, HTTPException, Response, status
from fastapi.encoders import jsonable_encoder
from fastapi.responses import FileResponse, JSONResponse, StreamingResponse
from fastapi.security import OAuth2PasswordRequestForm
from fastapi.staticfiles import StaticFiles
import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import uvicorn
from pydantic import ValidationError

from auth import (
    create_access_token,
    get_current_user_id,
    hash_password,
    verify_password,
)
from db import config
from db.config import close_database_connection, connect_to_database

from db.schema import (
    GeojsonFeatureSchema,
    GeojsonGeometrySchema,
    GeojsonPropertiesSchema,
    UserBase,
    UserCreate,
    UserInDB,
    UserPublic,
    WalkCreate,
    WalkSchema,
)


#####################################################
#                  DATABASE LIFESPAN                #
#####################################################
BASE_DIR = Path(__file__).resolve().parent
HTML_DIR = BASE_DIR / "html"


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """
    manage database connection startup and shutdown.

    args: app(FastAPI)

    yields: None
    """
    await connect_to_database()
    yield
    await close_database_connection()


IS_PROD = os.getenv("RENDER") == "true"

api_instance = FastAPI(
    lifespan=lifespan,
    docs_url=None if IS_PROD else "/docs",
    redoc_url=None if IS_PROD else "/redoc",
    openapi_url=None if IS_PROD else "/openapi.json",
)


#####################################################
#                       ROOT                        #
#####################################################
api_instance.mount("/static", StaticFiles(directory=HTML_DIR), name="static")


@api_instance.get("/", status_code=status.HTTP_200_OK)
async def read_root() -> FileResponse:
    """
    serve the main landing page.

    returns: home_page(FileResponse)
    """
    return FileResponse(HTML_DIR / "home.html")


@api_instance.get("/sitemap.xml", include_in_schema=False)
async def get_sitemap() -> Response:
    """
    serve the XML sitemap for search engine discovery.

    returns: sitemap_response(Response)
    """
    xml_content = """<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://sitemaps.org">
  <url>
    <loc>https://trashtrack-ro1h.onrender.com/</loc>
    <lastmod>2027-01-01</lastmod>
  </url>
</urlset>"""
    return Response(content=xml_content, media_type="application/xml")


@api_instance.get("/robots.txt", include_in_schema=False)
async def get_robots() -> Response:
    """
    serve crawler directives and sitemap location.

    returns: robots_response(Response)
    """
    robots_content = """User-agent: *
Allow: /
Disallow: /geojson
Disallow: /docs
Disallow: /redoc
Disallow: /openapi.json

Sitemap: https://trashtrack-ro1h.onrender.com/sitemap.xml"""
    return Response(content=robots_content, media_type="text/plain")


#####################################################
#                      WALKS                        #
#####################################################


@api_instance.get(
    "/walks", status_code=status.HTTP_200_OK, response_model=list[WalkSchema]
)
async def list_my_walks(
        current_user_id: UUID = Depends(get_current_user_id),
) -> list[WalkSchema]:
    """
    get all walks created by the current user.

    args: current_user_id(UUID)

    returns: user_walks(list[WalkSchema])
    """
    cursor = config.walks_collection.find({"walk_creator_id": current_user_id})
    walks = await cursor.to_list(length=1000)
    return [WalkSchema.model_validate(w) for w in walks]

@api_instance.post('/walks', status_code=status.HTTP_201_CREATED, response_model=WalkSchema)
async def create_walk(
        walk_in: WalkCreate,
        current_user_id: UUID = Depends(get_current_user_id),
) -> WalkSchema:
    """
    create a new walk and generate its GeoJSON point features.

    args: walk_in(WalkCreate), current_user_id(UUID)

    returns: created_walk(WalkSchema)
    """
    walk = WalkSchema(
        walk_creator_id=current_user_id,
        walk_coords=walk_in.walk_coords,
        walk_weight_oz=walk_in.walk_weight_oz
    )
    walk_data = walk.model_dump(by_alias=True)
    result = await config.walks_collection.insert_one(walk_data)
    await config.users_collection.update_one(
        {"_id": current_user_id},
        {"$push": {"user_walks": result.inserted_id}}
    )
    weight_per_point_oz = (
        walk.walk_weight_oz / len(walk.walk_coords) if walk.walk_coords else 0
    )
    geojson_features = [
        GeojsonFeatureSchema(
            geometry=GeojsonGeometrySchema(coordinates=coords),
            properties=GeojsonPropertiesSchema(
                walk_id=walk.walk_id,
                weight_oz=weight_per_point_oz,
                timestamp=walk.created_at,
            )
        ).model_dump(by_alias=True, mode="python")
        for coords in walk.walk_coords
    ]
    if geojson_features:
        await config.geojson_collection.insert_many(geojson_features)
    return walk


@api_instance.delete("/walks/{walk_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_walk(
        walk_id: UUID,
        current_user_id: UUID = Depends(get_current_user_id),
) -> Response:
    """
    delete a walk and its associated GeoJSON features.

    args: walk_id(UUID), current_user_id(UUID)

    returns: empty_response(Response)

    raises: HTTPException
    """
    walk = await config.walks_collection.find_one({"_id": walk_id})
    if walk is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Walk not found")
    if walk["walk_creator_id"] != current_user_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to delete this walk")
    await config.walks_collection.delete_one({"_id": walk_id})
    await config.users_collection.update_one(
        {"_id": current_user_id},
        {"$pull": {"user_walks": walk_id}}
    )
    await config.geojson_collection.delete_many({"properties.walk_id": walk_id})
    return Response(status_code=status.HTTP_204_NO_CONTENT)


#####################################################
#                       USERS                       #
#####################################################

DELETED_USER_ID = UUID("00000000-0000-0000-0000-000000000000")


@api_instance.post("/users", status_code=status.HTTP_201_CREATED, response_model=UserPublic)
async def create_user(payload: UserCreate) -> UserPublic:
    """
    register a new user account.

    args: payload(UserCreate)

    returns: created_user(UserPublic)

    raises: HTTPException
    """
    existing_user = await config.users_collection.find_one({"user_name": payload.user_name})
    if existing_user is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Username already exists"
        )
    new_user = UserInDB(
        user_name=payload.user_name,
        hashed_password=hash_password(payload.password)
    )
    await config.users_collection.insert_one(new_user.model_dump(by_alias=True))
    return UserPublic.model_validate(new_user.model_dump(by_alias=True))


@api_instance.post("/login")
async def login(form_data: OAuth2PasswordRequestForm = Depends(),) -> dict[str, str]:
    """
    authenticate a user and return a bearer access token.

    args: form_data(OAuth2PasswordRequestForm)

    returns: token_response(dict[str, str])

    raises: HTTPException
    """
    username = form_data.username.strip().lower()
    user = await config.users_collection.find_one({"user_name": username})
    if user is None or not verify_password(form_data.password, user["hashed_password"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    access_token = create_access_token(user["_id"])
    return {"access_token": access_token, "token_type": "bearer"}


@api_instance.get("/users/me", status_code=status.HTTP_200_OK, response_model=UserPublic)
async def retrieve_current_user(current_user_id: UUID = Depends(get_current_user_id),) -> UserPublic:
    """
    get the currently authenticated user's profile.

    args: current_user_id(UUID)

    returns: current_user(UserPublic)

    raises: HTTPException
    """
    user = await config.users_collection.find_one({"_id": current_user_id})
    if user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

    return UserPublic.model_validate(user)


@api_instance.put("/users/me", status_code=status.HTTP_200_OK)
async def update_current_user(user_name: str, current_user_id: UUID = Depends(get_current_user_id),) -> dict[str, str]:
    """
    update the currently authenticated user's username.

    args: user_name(str), current_user_id(UUID)

    returns: status_message(dict[str, str])

    raises: HTTPException
    """

    #Apply the same username validation rules used during account creation
    try:
        clean_name = UserBase(user_name=user_name).user_name
    except ValidationError as error:
        #Reject invalid usernames before updating the database
        raise HTTPException(
            status_code=422,
            detail=error.errors(include_context=False)
        )
    existing = await config.users_collection.find_one({"user_name": clean_name, "_id": {"$ne": current_user_id}})
    if existing:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Username already exists")
    await config.users_collection.update_one(
        {"_id": current_user_id},
        {"$set": {"user_name": clean_name}}
    )
    return {"message": "User updated successfully"}


@api_instance.delete("/users/me", status_code=status.HTTP_204_NO_CONTENT)
async def delete_current_user(current_user_id: UUID = Depends(get_current_user_id),) -> Response:
    """
    delete the current user and reassign their walks to the deleted user ID.

    args: current_user_id(UUID)

    returns: empty_response(Response)

    raises: HTTPException
    """
    result = await config.users_collection.delete_one({"_id": current_user_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    await config.walks_collection.update_many(
        {"walk_creator_id": current_user_id},
        {"$set": {"walk_creator_id": DELETED_USER_ID}}
    )
    return Response(status_code=status.HTTP_204_NO_CONTENT)


#####################################################
#                   REPORTS                         #
#####################################################


@api_instance.get("/geojson", status_code=status.HTTP_200_OK)
async def retrieve_geojson() -> JSONResponse:
    """
    get all GeoJSON features as a downloadable FeatureCollection.

    returns: feature_collection(JSONResponse)
    """
    cursor = config.geojson_collection.find({}, {"_id": 0})
    features = [doc async for doc in cursor]

    geojson_data = {
        "type": "FeatureCollection",
        "features": features
    }

    encoded_geojson = jsonable_encoder(geojson_data)

    return JSONResponse(
        content=encoded_geojson,
        headers={
            "Content-Disposition": 'attachment; filename="trashtrack.geojson"'
        }
    )


@api_instance.get("/health", status_code=status.HTTP_200_OK)
async def retrieve_status() -> dict[str, str]:
    """
    check if the API service is running.

    returns: health_status(dict[str, str])
    """
    return {
        "status": "alive"
    }


#####################################################
#                    LOW LEVEL REPORTS              #
#####################################################


@api_instance.get("/plot", status_code=status.HTTP_200_OK)
async def get_my_plot(current_user_id: UUID = Depends(get_current_user_id)) -> StreamingResponse:
    """
    generate a PNG line chart of trash collected per walk for the current user.

    args: current_user_id(UUID)

    returns: plot_image(StreamingResponse)
    """
    walks: list[dict[str, Any]] = await config.walks_collection.find(
        {"walk_creator_id": current_user_id},
        {"walk_weight_oz": 1, "_id": 0}
    ).to_list(length=1000)

    # Extract trash weight from each walk
    x: list[int] = []
    y: list[float] = []

    # Loop through the walks and extract the weight for plotting
    for index, walk in enumerate(walks, start=1):
        weight = walk.get("walk_weight_oz")
        if weight is not None:
            x.append(index)
            y.append(float(weight))

    # Theme colors from theme.css
    green = "#27834a"
    dark_green = "#183d2b"
    light_green = "#f4f7f4"
    text_color = "#444444"
    muted_color = "#777777"
    border_color = "#e1e9e3"

    # Create graph with extracted data using Matplotlib
    fig, ax = plt.subplots(figsize=(8, 5))
    fig.patch.set_facecolor(light_green)
    ax.set_facecolor("#ffffff")

    if y:
        ax.plot(
            x,
            y,
            marker="o",
            linewidth=2.2,
            markersize=6,
            color=green,
            markerfacecolor=dark_green,
            markeredgecolor=green,
        )

        ax.set_title("TrashTrack Trash Collection Report", color=green, pad=12)
        ax.set_xlabel("Walk Number", color=text_color)
        ax.set_ylabel("Trash Collected (oz)", color=text_color)
        ax.tick_params(colors=muted_color)

        for spine_name, spine in ax.spines.items():
            if spine_name in ("top", "right"):
                spine.set_visible(False)
            else:
                spine.set_color(border_color)

        ax.grid(True, color=border_color, linestyle="-", linewidth=0.8)
        ax.set_axisbelow(True)
    else:
        ax.text(
            0.5,
            0.5,
            "No walking records available",
            color=muted_color,
            ha="center",
            va="center",
        )
        ax.set_axis_off()

    # Save graph into memory
    buffer = io.BytesIO()
    fig.savefig(
        buffer,
        format="png",
        facecolor=fig.get_facecolor(),
        edgecolor="none",
        bbox_inches="tight",
    )

    # Reset the buffer position to the start
    buffer.seek(0)

    # Closing the figure to save on memory
    plt.close(fig)

    # Display the created PNG in the LowLevelReport
    return StreamingResponse(
        buffer,
        media_type="image/png"
    )

#####################################################
#                    SERVER                         #
#####################################################

if __name__ == "__main__":
    uvicorn.run(
        api_instance,
        host="127.0.0.1",
        port=8000
    )