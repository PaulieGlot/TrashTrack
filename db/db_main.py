from fastapi import FastAPI
from db.schema import UserSchema, WalkSchema
from db.config import collection

@app.post('/walks')
def create_walk(walk: WalkSchema):
    ...


@app.post('/users')
def create_user(user: UserSchema):
    ...

@app.put('/users/{user_id}')
def update_user(user_id: str):
    ...

@app.get('/users/{user_id}')
def retrieve_user_walks(user_id: str):
    ...


@app.get('')
def retrieve_geojson():
    ...


@app.get('/health')
def retrieve_status():
    ...