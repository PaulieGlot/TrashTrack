# Database connection
from uuid import UUID, uuid4
#Import BaseSettings to manage application settings
from pydantic_settings import BaseSettings

from pymongo import MongoClient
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


#Settings for MongoDB database
class Settings(BaseSettings):
    #Address used to connect to Mongo DB
    mongodb_url: str

    #Name of database use
    database_name: str


