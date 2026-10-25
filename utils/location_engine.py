from abc import ABC, abstractmethod

class LocationEngineABC(ABC):
    """abstract base class specifying necessary methods and attributes for any location engine."""
    @abstractmethod
    def get_user_lat_long(self) -> tuple[float, float] | None:
        """returns a tuple containing the user's latitude and longitude."""
        ...

    def lat_long_test(self) -> None:
        """prints off the coordinates in the terminal as a test. should write a tuple like (41.85, -87.65) ."""
        coordinates = self.get_user_lat_long()
        if not coordinates:
            print("Could not detect location.")        
            return None
        print(f"{coordinates}")
        return None

    def stop_stream(self) -> None:
        """simulate a stream"""
        print("Stopping Stream")