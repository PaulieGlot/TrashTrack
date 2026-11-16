import os
from client_side.utils.location_engine import LocationEngineABC
import geocoder  # type: ignore
from dotenv import load_dotenv

load_dotenv()

class GeocoderEngine(LocationEngineABC):
    """a location engine built around the geocoder library."""
    def get_user_lat_long(self) -> tuple[float, float] | None:
        """returns a tuple containing the user's latitude and longitude."""
        token = os.getenv("IPINFO_TOKEN")
        
        g = geocoder.ipinfo('me', key=token) if token else geocoder.ip('me')    # tell geocoder to use this machine's current public IP address. precision and accuracy not great but enough for PoC desktop app
        
        if not g.latlng:
            return None

        return float(g.latlng[0]), float(g.latlng[1])                           # geocoder.ip.latlng is a list of floats. we want a tuple since we know we need only lat and long for each entry


if __name__ == "__main__":
    engine = GeocoderEngine()
    engine.lat_long_test()