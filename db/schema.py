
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
    walk_coords: list[tuple[float, float]]
    walk_weight_oz: float


class GeojsonPointSchema(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    point_id: UUID = Field(
        default_factory=uuid4,
        alias="_id"
    )

    point_coords: tuple[float, float]
    point_weight_oz: float