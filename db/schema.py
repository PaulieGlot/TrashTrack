from beanie import Document, Link   # type: ignore
from pydantic import Field
from uuid import UUID, uuid4


class UserSchema(Document):
    user_id: UUID = Field(default_factory=uuid4, alias="_id")
    user_name: str
    user_walks: list[UUID] = []

    class Settings:
        name = "users"

class WalkSchema(Document):
    walk_id: UUID = Field(default_factory=uuid4, alias="_id")
    walk_creator_id: UUID
    walk_coords: list[tuple[float, float]]
    walk_weight_oz: float

    class Settings:
        name = "walks"