from uuid import UUID, uuid4
#Import BaseSettings to manage application settings
from pydantic_settings import BaseSettings

#Settings for MongoDB database
class Settings(BaseSettings):
    #Address used to connect to Mongo DB
    mongodb_url: str

    #Name of database use
    database_name: str


