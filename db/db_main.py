from fastapi import FastAPI
from db.schema import UserSchema, WalkSchema
from db.config import collection

@app.post('/walks')
def create_walk(walk: WalkSchema):
    ...


@app.post('/users')
def create_user(user: UserSchema):
    ...

@app.put('')
def update_user()


@app.get('/health')
def retrieve_status():
    ...

