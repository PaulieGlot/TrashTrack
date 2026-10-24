from utils.location_engine import LocationEngineABC                        # type: ignore


class GpsEngine(LocationEngineABC):
    """a location engine built around the android gps api."""
    def get_user_lat_long(self) -> tuple[float, float] | None:
        """returns a tuple containing the user's latitude and longitude."""
        return (0,0)


if __name__ == "__main__":
    engine = GpsEngine()
    engine.lat_long_test()
