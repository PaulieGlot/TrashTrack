from abc import ABC, abstractmethod
import logging

class LocationEngineABC(ABC):
    """abstract base class specifying necessary methods and attributes for any location engine. if we have to edit this, it's kind of a big deal."""
    @abstractmethod
    def get_user_lat_long(self) -> tuple[float, float] | None:
        """returns a tuple containing the user's latitude and longitude."""
        ...

    def lat_long_test(self) -> None:
        """logs the coordinates as a test. should write a tuple like (41.85, -87.65) ."""
        coordinates = self.get_user_lat_long()

        if not coordinates:
            logging.error("Could not detect location.")        
            return None

        logging.info(f"{coordinates}")
        return None
