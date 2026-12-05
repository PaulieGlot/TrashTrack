
import os
from dotenv import load_dotenv
from pymongo import AsyncMongoClient
import logging

load_dotenv("config.env")

mongo_uri = os.getenv("MONGO_URI")
db_name = os.getenv("DB_NAME", "TrashTrack")

if not mongo_uri:
    raise ValueError("MONGO_URI is missing from .env")

client = AsyncMongoClient(
    mongo_uri,
    uuidRepresentation="standard",
    serverSelectionTimeoutMS=10000
)

db = client[db_name]

users_collection = db["users"]
walks_collection = db["walks"]
geojson_collection = db["geojson"]


async def connect_to_database() -> None:
    """
    open connection to database and ensure database integrity.

    raises: ConnectionError    
    """
    try:
        await client.admin.command("ping")
        logging.info("Connected successfully!")

        existing_collections = await db.list_collection_names()

        if "users" not in existing_collections:
            await db.create_collection("users")
        if "walks" not in existing_collections:
            await db.create_collection("walks")
        if "geojson" not in existing_collections:
            await db.create_collection("geojson")
        logging.info("Collections verified!")

        await users_collection.create_index(
            [("user_name", 1)],
            unique=True
        )
        logging.info("Unique username index verified!")

        await geojson_collection.create_index(
            [("geometry", "2dsphere")]
        )
        logging.info("Geospatial index verified!")

    except Exception as e:
        raise ConnectionError(
            f"MongoDB connection failed: {e}"
        ) from e


async def close_database_connection() -> None:
    """terminate connection to database."""
    await client.close()