from utils.location_engine import LocationEngineABC                        # type: ignore
from plyer import gps

class GpsEngine(LocationEngineABC):
    """A hardware-driven location engine built around the Android GPS API."""

    def __init__(self):
        self._lat: float | None = None
        self._lon: float | None = None
        self._gps_active: bool = False
        self._start_hardware_stream()

    def _start_hardware_stream(self) -> None:
        """Configures and boots up the underlying background satellite telemetry receiver loop."""
        try:
            gps.configure(on_location=self._on_location, on_status=self._on_status)
            gps.start(minTime=1000, minDistance=1)
            self._gps_active = True
        except NotImplementedError:
            print("[GpsEngine] Error: GPS hardware APIs are unavailable on this platform.")

    def _on_location(self, **kwargs) -> None:
        """asynchronous callback executed by plyer when coordinates shift."""
        self._lat = kwargs.get("lat")
        self._lon = kwargs.get("lon")

    def _on_status(self, stype, status) -> None:
        pass

    def get_user_lat_long(self) -> tuple[float, float] | None:
        """returns most recent cached latitude and longitude coordinates."""
        if self._lat is not None and self._lon is not None:
            return self._lat, self._lon
        return None

    def stop_stream(self) -> None:
        """safely stops active background hardware GPS updates."""
        if self._gps_active:
            try:
                gps.stop()
            except NotImplementedError:
                pass
            self._gps_active = False
            print("[GpsEngine] Hardware satellite tracking stream terminated.")
