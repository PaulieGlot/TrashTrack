from uuid import UUID, uuid4
# from pydantic_settings import BaseSettings
import os
from dotenv import load_dotenv
from pymongo import MongoClient
from urllib.parse import quote_plus

# load .env file
load_dotenv()
db_host=os.environ.get("DB_HOST")
db_port=os.environ.get("DB_PORT", "27017")
db_user=os.environ.get("DB_USER")
db_password=os.environ.get("DB_PASSWORD")
db_name=os.environ.get("DB_NAME", "TrashTrack")

# ensure we have login creds
if db_user and db_password:
    # has to be strained through a url, so make sure we escape chars as needed
    user_escaped = quote_plus(db_user)
    pass_escaped = quote_plus(db_password)
    uri = f"mongodb://{user_escaped}:{pass_escaped}@{db_host}:{db_port}/{db_name}?authSource=admin"
else:
    uri = f"mongodb://{db_host}:{db_port}/{db_name}"

client = MongoClient(uri)

try:
    client.admin.command("ping")
    print("Connected successfully")
    client.close()
except Exception as e:
    raise Exception(
        "The following error occurred: ", e)


# create database 
db = client[db_name]

# create collections
collection = db['users']
collection = db['walks']



# Settings for MongoDB database
# class Settings(BaseSettings):
#     #Address used to connect to Mongo DB
#     mongodb_url: str
#     Name of database use
#     database_name: str


