
from contextlib import asynccontextmanager
from fastapi import FastAPI
from db.schema import UserSchema, WalkSchema
from db.config import (
    users_collection,
    walks_collection,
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
#                       TEST                        #
#####################################################

@api_instance.get('/')
async def read_root():
    return {"message": "Hello, FastAPI!"}


#####################################################
#                      WALKS                        #
#####################################################

@api_instance.post('/walks')
async def create_walk(walk: WalkSchema):
    ...


@api_instance.delete('/walks/{walk_id}')
async def delete_walk(walk_id: UUID):
    ...


#####################################################
#                       USERS                       #
#####################################################

@api_instance.post('/users')
async def create_user(user: UserSchema):
    ...


@api_instance.get('/users/{user_id}')
async def retrieve_user_walks(user_id: UUID):
    ...


@api_instance.put('/users/{user_id}')
async def update_user(user_id: UUID, user_name: str):
    ...


@api_instance.delete('/users/{user_id}')
async def delete_user(user_id: UUID):
    ...


#####################################################
#                       REPORTS                     #
#####################################################

@api_instance.get('/geojson')
async def retrieve_geojson():
    ...


@api_instance.get('/health')
async def retrieve_status():
    return {"status": "healthy"}


#####################################################
#                    SERVER                         #
#####################################################

if __name__ == "__main__":
    uvicorn.run(
        api_instance,
        host="127.0.0.1",
        port=8000
    )
