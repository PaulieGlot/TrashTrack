from uuid import uuid4, UUID


class WalkRecord():
    """class defining attributes and methods for building a walk record which can be stored in a mongo database."""
    def __init__(self) -> None:
        """very basic constructor."""
        self.walk_id: UUID = uuid4()
        self.coords_list: list[tuple[float, float]] = []
        self.total_weight_oz: float = 0
        self.weight_per_point_oz: float = 0
        self.associated_user_id: UUID = 0

    def set_total_weight_oz(self, weight_oz: float) -> None:
        """sets the total weight of garbage collected for this walk."""
        self.total_weight_oz = weight_oz
    
    def add_lat_long_pair(self, coords: tuple[float, float]) -> None:
        """adds the specified lat-long pair to the path of this walk."""
        self.coords_list.append(coords)

    def reckon_weight_per_point(self) -> None:
        """determines how much garbage, on average, was collected at each point on the path of this walk."""
        if len(self.coords_list):
            self.weight_per_point_oz = self.total_weight_oz / float(len(self.coords_list))
    
    def set_associated_user_id(self, associated_user_id: UUID) -> None:
        self.associated_user_id = associated_user_id

    def __str__(self) -> str:
        """defines user-readable string representation"""
        string_representation = (
            f"""WalkRecord Object with ID {self.walk_id}\n"""
            f"""Associated with User ID {self.associated_user_id}\n"""
            f"""Contains {len(self.coords_list)} recorded locations\n"""
            f"""Accounts {self.total_weight_oz} of garbage - {self.weight_per_point_oz} per recorded location\n"""
        )
        return string_representation


if __name__ == "__main__":
    record = WalkRecord()
    for i in range(1000):
        record.add_lat_long_pair((float(i), float(i)))
    print(record)