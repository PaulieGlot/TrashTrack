# Database connection
from uuid import UUID, uuid4
#Import BaseSettings to manage application settings
from pydantic_settings import BaseSettings
import os
from dotenv import load_dotenv
from pymongo import MongoClient

# Load the .env file
load_dotenv()
DB_HOST=os.environ.get("DB_HOST")
DB_PORT=os.environ.get(""DB_PORT", 27017")
DB_USER=os.environ.get("DB_USER")
DB_PASSWORD=os.environ.get("DB_PASSWORD")
DB_NAME=os.environ.get("DB_NAME", "test")
uri = "mongodb+srv://villarruelm_db_user:<db_password>@trashtrackdb.re9wiil.mongodb.net/"
client = MongoClient(uri)
try:
    client.admin.command("ping")
    print("Connected successfully")
    client.close()

except Exception as e:
    raise Exception(
        "The following error occurred: ", e)


# create database 
db = client['TrashTrack']

# create collection/table
collection = db['users']


collection = db['walks']


# Access the variables using os.environ
port = os.environ.get("PORT", 3000)
db_user = os.environ.get("DB_USER")

print(f"Server running on port {port}")
print(f"Database User: {db_user}")





#Settings for MongoDB database
#class Settings(BaseSettings):
    #Address used to connect to Mongo DB
    #mongodb_url: str

    #Name of database use
    #database_name: str


