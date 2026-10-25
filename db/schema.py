from pydantic import BaseModel
from uuid import UUID

class UserSchema(BaseModel):
    user_id: UUID
    user_name: str
    user_walks: list[UUID]


class WalkSchema(BaseModel):
    walk_id: UUID
    walk_user_id: UUID
    walk_coords: list[tuple[float, float]]
    walk_weight_oz: float
    walk_weight_per_point_oz: float
    