import os
import requests
import logging
from dotenv import load_dotenv
from utils.location_engine import LocationEngineABC

load_dotenv("config.env")


class GeocoderEngine(LocationEngineABC):
    """a location engine built around direct requests to the IPinfo API."""

    def get_user_lat_long(self) -> tuple[float, float] | None:
        """
        find user's location through request to ipinfo.
        
        returns: `(latitude, longitude)` tuple, or None
        """
        token = os.getenv("IPINFO_TOKEN")
        
        url = f"https://ipinfo.io/json"
        if token:
            url += f"?token={token}"

        try:
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            loc = data.get("loc")  # IPinfo returns location as a "lat,lon" string

            if not loc:
                return None

            lat_str, lon_str = loc.split(",")
            return float(lat_str), float(lon_str)

        except requests.RequestException as error:
            logging.error("IPinfo request error: %s", error)
            return None
        except (ValueError, KeyError) as error:
            logging.error("[GeocoderEngine] Error parsing coordinate data: %s", error)
            return None


if __name__ == "__main__":
    engine = GeocoderEngine()
    engine.lat_long_test()