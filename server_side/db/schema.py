from datetime import datetime, timezone
from typing import Literal
from uuid import UUID, uuid4

from pydantic import BaseModel, ConfigDict, Field, field_validator


def utc_now() -> datetime:
    """get current UTC timestamp."""
    return datetime.now(timezone.utc)


class UserBase(BaseModel):
    """shared user attributes and validation."""

    user_name: str = Field(min_length=1, max_length=30)

    @field_validator("user_name")
    @classmethod
    def validate_username(cls, username: str) -> str:
        """
        normalizes and validates ausername.

        args: username(str)

        returns: username(str)

        raises: ValueError
        """
        username = username.strip().lower()

        if not username:
            raise ValueError("Username cannot be empty")
        return username


class UserCreate(UserBase):
    """schema for user registration requests."""

    password: str = Field(min_length=8, max_length=128)


class UserInDB(UserBase):
    """schema for user document in database."""

    model_config = ConfigDict(populate_by_name=True)

    user_id: UUID = Field(default_factory=uuid4, alias="_id")
    hashed_password: str
    user_walks: list[UUID] = Field(default_factory=list)


class UserPublic(UserBase):
    """schema for public facing user data."""

    model_config = ConfigDict(populate_by_name=True)

    user_id: UUID = Field(alias="_id")
    user_walks: list[UUID] = Field(default_factory=list)


class WalkCreate(BaseModel):
    """basic schema for Walk documents."""

    walk_coords: list[tuple[float, float]] = Field(min_length=1)
    walk_weight_oz: float = Field(ge=0)

    @field_validator("walk_coords")
    @classmethod
    def validate_coordinates(cls, coordinates: list[tuple[float, float]]) -> list[tuple[float, float]]:
        """
        validates that all (longitude, latitude) pairs fall within geographic bounds.

        args: coordinates(list[tuple[float, float]])

        returns: coordinates(list[tuple[float, float]])

        raises: ValueError
        """
        for longitude, latitude in coordinates:
            if not -90 <= latitude <= 90:
                raise ValueError("Invalid latitude")
            if not -180 <= longitude <= 180:
                raise ValueError("Invalid longitude")
        return coordinates


class WalkSchema(WalkCreate):
    """fully formed Walk document with metadata."""

    model_config = ConfigDict(populate_by_name=True)
    walk_id: UUID = Field(default_factory=uuid4, alias="_id")
    walk_creator_id: UUID
    created_at: datetime = Field(default_factory=utc_now)


class GeojsonGeometrySchema(BaseModel):
    """geometry, specifically a point, of a GeoJSON feature."""

    type: Literal["Point"] = "Point"
    coordinates: tuple[float, float]


class GeojsonPropertiesSchema(BaseModel):
    """properties of a GeoJSON feature."""

    walk_id: UUID
    weight_oz: float
    timestamp: datetime | None = None


class GeojsonFeatureSchema(BaseModel):
    """GeoJSON feature with location geometry and properties."""

    model_config = ConfigDict(populate_by_name=True)

    feature_id: UUID = Field(
        default_factory=uuid4,
        alias="_id"
    )
    type: Literal["Feature"] = "Feature"
    geometry: GeojsonGeometrySchema
    properties: GeojsonPropertiesSchema