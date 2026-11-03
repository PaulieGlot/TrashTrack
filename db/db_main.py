from fastapi import FastAPI
from db.schema import UserSchema, WalkSchema
from db.config import collection
from uuid import UUID
import asyncio
import uvicorn

api_instance = FastAPI()

#####################################################
#                       TEST                        #
#####################################################
@api_instance.get('/')
def read_root():
    return {"message": "Hello, FastAPI!"}


#####################################################
#                      WALKS                        #
#####################################################
@api_instance.post('/walks')
def create_walk(walk: WalkSchema):
    ...


@api_instance.delete('/walks/{walk_id}')
def delete_walk(walk_id: UUID):
    ...

#####################################################
#                       USERS                       #
#####################################################
@api_instance.post('/users')
def create_user(user: UserSchema):
    ...


@api_instance.get('/users/{user_id}')
def retrieve_user_walks(user_id: UUID):
    ...


@api_instance.put('/users/{user_id}')
def update_user(user_id: UUID, user_name: str):
    ...


@api_instance.delete('/users/{user_id}')
def delete_user(user_id: UUID):
    ...

#####################################################
#                       REPORTS                     #
#####################################################
@api_instance.get('')
def retrieve_geojson():
    ...


@api_instance.get('/health')
def retrieve_status():
    ...




async def start_uvicorn():
    config = uvicorn.Config(
        api_instance,
        host="127.0.0.1",
        port=8000
    )
    server = uvicorn.Server(config)
    await server.serve()

async def main():
    await asyncio.gather(
        start_uvicorn()
    )

if __name__ == "__main__":
    asyncio.run(main())