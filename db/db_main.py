from fastapi import FastAPI
from db.schema import UserSchema, WalkSchema
from db.config import collection
from uuid import UUID

api_instance = FastAPI()

#####################################################
#                      WALKS                        #
#####################################################
@app.post('/walks')
def create_walk(walk: WalkSchema):
    ...


@app.delete('/walks/{walk_id}')
def delete_walk(walk_id: UUID):
    ...

#####################################################
#                       USERS                       #
#####################################################
@app.post('/users')
def create_user(user: UserSchema):
    ...


@app.get('/users/{user_id}')
def retrieve_user_walks(user_id: UUID):
    ...


@app.put('/users/{user_id}')
def update_user(user_id: UUID, user_name: str):
    ...


@app.delete('/users/{user_id}')
def delete_user(user_id: UUID):
    ...

#####################################################
#                       REPORTS                     #
#####################################################
@app.get('')
def retrieve_geojson():
    ...


@app.get('/health')
def retrieve_status():
    ...
