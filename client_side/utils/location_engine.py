from abc import ABC, abstractmethod
import logging

class LocationEngineABC(ABC):
    """abstract base class specifying necessary methods and attributes for any location engine. if we have to edit this, it's kind of a big deal."""
    @abstractmethod
    def get_user_lat_long(self) -> tuple[float, float] | None:

        """
        find user's location in lat, long format.

        returns: `(latitude, longitude)` tuple, or None
        """
        ...

    def lat_long_test(self) -> None:
        """
        log user coordinates as a test.
        """
        coordinates = self.get_user_lat_long()

        if not coordinates:
            logging.error("Could not detect location.")        
            return None

        logging.info(f"{coordinates}")
        return None
