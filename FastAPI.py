import asyncio
import uvicorn
from fastapi import FastAPI
from kivy.app import App
from kivy.uix.label import Label 

api = FastAPI()

class MyApp(App):
    def build(self):
        return Label(text="Hello, Kivy!")

app = MyApp()

@api.get('/')
def read_root():
    return {"message": "Hello, FastAPI!"}

async def start_kivyapp():
    await app.async_run(async_lib="asyncio")

async def start_uvicorn():
    config = uvicorn.Config(
        api,
        host="127.0.0.1",
        port=8000
    )
    server = uvicorn.Server(config)
    await server.serve()

async def main():
    await asyncio.gather(
        start_kivyapp(),
        start_uvicorn()
    )

if __name__ == "__main__":
    asyncio.run(main())