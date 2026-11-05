
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from db.schema import (
    UserSchema,
    WalkSchema,
    GeojsonFeatureSchema,
    GeojsonGeometrySchema,
    GeojsonPropertiesSchema
)
from db.config import (
    db,
    users_collection,
    walks_collection,
    geojson_collection,
    connect_to_database,
    close_database_connection
)
from uuid import UUID
import uvicorn


#####################################################
#                  DATABASE LIFESPAN                #
#####################################################

@asynccontextmanager
async def lifespan(app: FastAPI):
    await connect_to_database()

    yield

    await close_database_connection()


api_instance = FastAPI(lifespan=lifespan)


#####################################################
#                       ROOT                        #
#####################################################

@api_instance.get('/')
async def read_root():
    return {"message": "Hello, FastAPI!"}


#####################################################
#                      WALKS                        #
#####################################################

@api_instance.post('/walks')
async def create_walk(walk: WalkSchema):
    walk_data = walk.model_dump(by_alias=True)

    result = await walks_collection.insert_one(walk_data)
    
    print("Inserted ID:", result.inserted_id)
    print("Database:", walks_collection.database.name)
    print("Collections:", await db.list_collection_names())

    user_result = await users_collection.update_one(
        {"_id": walk.walk_creator_id},
        {
            "$push": {
                "user_walks": result.inserted_id
            }
        }
    )

    if user_result.matched_count == 0:
        await walks_collection.delete_one({"_id": result.inserted_id})

        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    geojson_features = []

    weight_per_point_oz = (
        walk.walk_weight_oz / len(walk.walk_coords)
    )

    for coords in walk.walk_coords:

        feature = GeojsonFeatureSchema(
            geometry=GeojsonGeometrySchema(
                coordinates=coords
            ),
            properties=GeojsonPropertiesSchema(
                weight_oz=weight_per_point_oz
            )
        )

        geojson_features.append(
            feature.model_dump(
                by_alias=True,
                mode="python"
            )
        )

    if geojson_features:
        await geojson_collection.insert_many(geojson_features)

    return {
        "code": 201,
        "response": "Created",
        "walk": walk.model_dump(mode="json")
    }



@api_instance.delete('/walks/{walk_id}')
async def delete_walk(walk_id: UUID):
    ...


#####################################################
#                       USERS                       #
#####################################################

DELETED_USER_ID = UUID("00000000-0000-0000-0000-000000000000")


@api_instance.post('/users')
async def create_user(user: UserSchema):
    user_data = user.model_dump(by_alias=True)

    result = await users_collection.insert_one(user_data)

    print("Inserted ID:", result.inserted_id)
    print("Database:", users_collection.database.name)
    print("Collections:", await db.list_collection_names())

    return {
        "code": "201",
        "response": "Created",
        "user": user.model_dump(mode="json")
    }


@api_instance.get('/users/{user_id}')
async def retrieve_user(user_id: UUID):

    user = await users_collection.find_one({
        "_id": user_id
    })

    if user is None:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    return {
        "code": 200,
        "response": "Retrieved",
        "user": UserSchema.model_validate(user).model_dump(mode="json")
    }


@api_instance.put('/users/{user_id}')
async def update_user(user_id: UUID, user_name: str):
    ...


@api_instance.delete('/users/{user_id}')
async def delete_user(user_id: UUID):

    result = await users_collection.delete_one({
        "_id": user_id
    })

    if result.deleted_count == 0:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    await walks_collection.update_many(
        # where
        {"walk_creator_id": user_id},

        {"$set": {
            "walk_creator_id": DELETED_USER_ID
        }}
    )

    return {
        "code": 200,
        "response": "Deleted, walks assigned to null user"
    }


#####################################################
#                   REPORTS                         #
#####################################################

@api_instance.get('/geojson')
async def retrieve_geojson():

    cursor = geojson_collection.find({})

    features = await cursor.to_list(length=None)

    for feature in features:
        feature.pop("_id", None)

    return {
        "type": "FeatureCollection",
        "features": features
    }


@api_instance.get('/health')
async def retrieve_status():
    return {
        "status": "alive"
    }


#####################################################
#                    SERVER                         #
#####################################################

if __name__ == "__main__":
    uvicorn.run(
        api_instance,
        host="127.0.0.1",
        port=8000
    )
