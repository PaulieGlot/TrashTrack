class WalkRecord():

    def __init__(self) -> None:
        self.coords_list: list[tuple[float, float]]
        self.total_weight_oz: float = 0
        self.weight_per_point_oz: float = 0


    def set_total_weight(self, weight_oz: float) -> None:
        self.total_weight_oz = weight_oz

    def reckon_weight_per_point(self) -> None:
        self.weight_per_point_oz = self.total_weight_oz / float(len(self.coords_list))

    
    def add_lat_long_pair(self, coords: tuple[float, float]) -> None:
        self.coords_list.append(coords)