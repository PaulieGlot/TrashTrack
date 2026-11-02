from fastapi import FastAPI
from db.schema import UserSchema, WalkSchema
from db.config import collection

@app.post('/walks')
def create_walk(walk: WalkSchema):
    ...


@app.post('/users')
def create_user(user: UserSchema):
    ...


@app.get('/health')
def retreive_status():
    ...