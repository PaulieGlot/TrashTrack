
from pydantic import BaseModel, Field, ConfigDict, field_validator
from uuid import UUID, uuid4
from typing import Literal


class UserSchema(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    user_id: UUID = Field(
        default_factory=uuid4,
        alias="_id"
    )

    user_name: str = Field(
        min_length=1,
        max_length=30
    )

    user_walks: list[UUID] = Field(default_factory=list)

    @field_validator("user_name")
    @classmethod
    def validate_username(cls, value: str):
        value = value.strip().lower()

        if not value:
            raise ValueError("Username cannot be empty")

        return value

#3 new classes made, UserCreate, UserInDB, and UserPublic
class UserCreate(UserBase): 
    password str = Field(min_length=8, max_length=128)

class UserInDB(UserBase):
    model_config = ConfigDict(populate_by_name=True)

    user_id: UUID = Field(default_factory=uuid4, alias="_id")
    hashed_password: str
    user_walks: list[UUID] = Field(default_factory=list)

class UserPublic(UserBase):
    model_config = ConfigDict(populate_by_name=True)    

    user_id: UUID = Field(alias = "_id")
    user_walks: list[UUID] = Field(default_factory=list)
                          
#Mistake Above?

class WalkSchema(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    walk_id: UUID = Field(
        default_factory=uuid4,
        alias="_id"
    )

    walk_creator_id: UUID
    walk_coords: list[tuple[float, float]] = Field(min_length=1)
    walk_weight_oz: float = Field(ge=0)

    @field_validator("walk_coords")
    @classmethod
    def validate_coordinates(cls, coordinates):
        for longitude, latitude in coordinates:
            if not -90 <= latitude <= 90:
                raise ValueError("Invalid latitude")

            if not -180 <= longitude <= 180:
                raise ValueError("Invalid longitude")

        return coordinates


class GeojsonGeometrySchema(BaseModel):

    type: Literal["Point"] = "Point"

    coordinates: tuple[float, float]


class GeojsonPropertiesSchema(BaseModel):
    walk_id: UUID
    weight_oz: float


class GeojsonFeatureSchema(BaseModel):
    
    model_config = ConfigDict(populate_by_name=True)

    feature_id: UUID = Field(
        default_factory=uuid4,
        alias="_id"
    )

    type: Literal["Feature"] = "Feature"

    geometry: GeojsonGeometrySchema

    properties: GeojsonPropertiesSchema