from utils.location_engine import LocationEngineABC                        # type: ignore
from kivy.clock import mainthread                                          # Required for safe UI updates
from plyer import gps
import logging


class GpsEngine(LocationEngineABC):
    """hardware-driven location engine built around Android GPS API."""

    def __init__(self) -> None:
        self._lat: float | None = None
        self._lon: float | None = None
        self._gps_active: bool = False
        self._start_hardware_stream()

    def _start_hardware_stream(self) -> None:
        try:
            gps.configure(on_location=self._on_location, on_status=self._on_status)
            gps.start(minTime=1000, minDistance=1)
            self._gps_active = True
        except NotImplementedError:
            logging.error("[GpsEngine] Error: GPS hardware APIs are unavailable on this platform.")

    @mainthread
    def _on_location(self, **kwargs) -> None:
        """asynchronous callback executed by Plyer when coordinates shift."""
        self._lat = kwargs.get("lat")
        self._lon = kwargs.get("lon")

    def _on_status(self, stype, status) -> None:
        pass

    def get_user_lat_long(self) -> tuple[float, float] | None:
        """
        find user's location from cached Android GPS updates.

        returns: `(latitude, longitude)` tuple, or None
        """
        if self._lat is not None and self._lon is not None:
            return self._lat, self._lon
        return None

    def stop_stream(self) -> None:
        """stop active GPS hardware stream."""
        if self._gps_active:
            try:
                gps.stop()
            except NotImplementedError:
                pass
            self._gps_active = False
