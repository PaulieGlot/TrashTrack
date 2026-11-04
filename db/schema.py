
from pydantic import BaseModel, Field, ConfigDict
from uuid import UUID, uuid4


class UserSchema(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    user_id: UUID = Field(
        default_factory=uuid4,
        alias="_id"
    )

    user_name: str
    user_walks: list[UUID] = Field(default_factory=list)


class WalkSchema(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    walk_id: UUID = Field(
        default_factory=uuid4,
        alias="_id"
    )

    walk_creator_id: UUID
    walk_coords: list[tuple[float, float]] = Field(min_length=1)
    walk_weight_oz: float


class GeojsonGeometrySchema(BaseModel):

    type: str = "Point"

    coordinates: tuple[float, float]


class GeojsonPropertiesSchema(BaseModel):

    weight_oz: float


class GeojsonFeatureSchema(BaseModel):

    model_config = ConfigDict(populate_by_name=True)

    feature_id: UUID = Field(
        default_factory=uuid4,
        alias="_id"
    )

    type: str = "Feature"

    geometry: GeojsonGeometrySchema

    properties: GeojsonPropertiesSchema