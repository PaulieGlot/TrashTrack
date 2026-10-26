from schema import UserSchema, WalkSchema


from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException, status
from motor.motor_asyncio import AsyncIOMotorClient
from beanie import init_beanie
from uuid import UUID
from pydantic import BaseModel


# Lifespan event handler to initialize Beanie on startup
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Connect to MongoDB (adjust connection string if using MongoDB Atlas or Docker)
    client = AsyncIOMotorClient("mongodb://localhost:27017")
    
    # Initialize Beanie with the database and document models
    await init_beanie(
        database=client.walk_database, 
        document_models=[UserSchema, WalkSchema]
    )
    yield
    client.close()


app = FastAPI(title="Walk Tracker API", lifespan=lifespan)


# --- Pydantic Request Payloads ---

class UserCreate(BaseModel):
    user_name: str


class WalkCreate(BaseModel):
    walk_coords: list[tuple[float, float]]
    walk_weight_oz: float


# --- API Endpoints ---

@app.post("/users/{user_id}/walks", response_model=WalkSchema, status_code=status.HTTP_201_CREATED)
async def create_walk(user_id: UUID, payload: WalkCreate):
    # 1. Verify user exists
    user = await UserSchema.get(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    # 2. Create and insert the walk
    walk = WalkSchema(
        walk_creator_id=user_id,
        walk_coords=payload.walk_coords,
        walk_weight_oz=payload.walk_weight_oz
    )
    await walk.insert()

    # 3. Append walk ID to the user's list and save
    user.user_walks.append(walk.walk_id)
    await user.save()

    return walk


@app.get("/users/{user_id}", response_model=dict)
async def get_user_with_walks(user_id: UUID):
    # 1. Fetch user
    user = await UserSchema.get(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    # 2. Fetch all walks associated with this user's walk list
    walks = await WalkSchema.find(WalkSchema.walk_creator_id == user_id).to_list()

    # 3. Return combined response
    return {
        "user": user,
        "walks": walks
    }
