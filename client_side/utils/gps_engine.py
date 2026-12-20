import logging
import threading
from typing import Callable

from kivy.clock import Clock
from kivy.utils import platform

from utils.location_engine import LocationEngineABC  # type: ignore

DEFAULT_FIX_TIMEOUT_SECONDS = 15.0
WAKE_LOCK_TAG = "TrashTrack:GpsTrackingLock"


def _run_on_main_then_ui(func: Callable[[], None]) -> None:
    """
    hop onto kivy's main thread first via Clock, then run func on android's UI thread if we can.
    worker threads don't get the app classloader on android, so jnius imports have to happen here.

    args: func(Callable[[], None])
    """
    def _on_kivy_main(_dt: float) -> None:
        if platform == "android":
            try:
                from android.runnable import run_on_ui_thread  # type: ignore

                run_on_ui_thread(func)()
                return
            except Exception as error:
                logging.debug(
                    "[GpsEngine] run_on_ui_thread unavailable, running on Kivy main thread: %s",
                    error,
                )
        func()

    Clock.schedule_once(_on_kivy_main, 0)


class GpsEngine(LocationEngineABC):
    """
    hardware-driven location engine built directly around android's LocationManager API.
    runs in activity mode by default, or service mode when passed android_context.
    """

    def __init__(
            self,
            fix_timeout: float = DEFAULT_FIX_TIMEOUT_SECONDS,
            keep_awake: bool = True,
            min_time_ms: int = 1000,
            min_distance_m: float = 0.0,
            android_context=None,
            on_location: Callable[[float, float], None] | None = None,
    ) -> None:
        """
        set up thread state and kick off permissions + GPS stream (in Activity mode).

        args: fix_timeout(float), keep_awake(bool), min_time_ms(int), min_distance_m(float),
              android_context(Android Context/Service | None),
              on_location(Callable[[float, float], None] | None)
        """
        self._lock = threading.Lock()
        self._fix_event = threading.Event()
        self._location: tuple[float, float] | None = None
        self._gps_active: bool = False
        self._stopped: bool = False
        self._fix_timeout: float = fix_timeout
        self._keep_awake: bool = keep_awake
        self._min_time_ms: int = min_time_ms
        self._min_distance_m: float = min_distance_m
        self._android_context = android_context
        self._on_location = on_location
        self._service_mode: bool = android_context is not None
        self._wake_lock = None
        self._location_manager = None
        self._listener = None

        # service mode skips kivy's clock and lets the caller run run_blocking()
        if not self._service_mode:
            Clock.schedule_once(lambda _dt: self._request_permissions_and_start(), 0)

    def _get_android_context(self):
        """return the supplied android service/context, or fall back to PythonActivity.mActivity."""
        if self._android_context is not None:
            return self._android_context

        from jnius import autoclass  # type: ignore

        PythonActivity = autoclass("org.kivy.android.PythonActivity")
        return PythonActivity.mActivity

    def _acquire_wake_lock(self) -> None:
        """grab a partial wake lock so android keeps polling when the screen is locked."""
        if not self._keep_awake or (not self._service_mode and platform != "android"):
            return

        with self._lock:
            if self._stopped or self._wake_lock is not None:
                return

        try:
            from jnius import autoclass  # type: ignore

            Context = autoclass("android.content.Context")
            PowerManager = autoclass("android.os.PowerManager")

            context = self._get_android_context()
            if not context:
                return

            power_manager = context.getSystemService(Context.POWER_SERVICE)
            wake_lock = power_manager.newWakeLock(
                PowerManager.PARTIAL_WAKE_LOCK,
                WAKE_LOCK_TAG,
            )
            wake_lock.setReferenceCounted(False)
            wake_lock.acquire()

            with self._lock:
                self._wake_lock = wake_lock
            logging.info("[GpsEngine] Acquired partial wake lock.")
        except Exception as error:
            logging.warning("[GpsEngine] Unable to acquire wake lock: %s", error)

    def _release_wake_lock(self) -> None:
        """release the partial wake lock if we're still holding one."""
        with self._lock:
            wake_lock = self._wake_lock
            self._wake_lock = None

        if wake_lock is None:
            return

        try:
            if wake_lock.isHeld():
                wake_lock.release()
                logging.info("[GpsEngine] Released partial wake lock.")
        except Exception as error:
            logging.warning("[GpsEngine] Unable to release wake lock: %s", error)

    def _build_android_listener(self):
        """
        build a native android LocationListener proxy.
        handles both single Location and android 12+ List<Location> callbacks (plyer misses the list one).

        returns: _AndroidLocationListener instance
        """
        from jnius import PythonJavaClass, java_method  # type: ignore

        engine = self

        class _AndroidLocationListener(PythonJavaClass):
            __javainterfaces__ = ["android/location/LocationListener"]
            __javacontext__ = "app"

            @java_method("(Landroid/location/Location;)V", name="onLocationChanged")
            def onLocationChanged_single(self, location) -> None:
                """handle single Location callback from older android APIs."""
                if location is not None:
                    engine._record_location(
                        location.getLatitude(),
                        location.getLongitude(),
                    )

            @java_method("(Ljava/util/List;)V", name="onLocationChanged")
            def onLocationChanged_list(self, locations) -> None:
                """handle batched List<Location> callback added in android 12 (API 31)."""
                if locations is None:
                    return
                size = locations.size()
                if size <= 0:
                    return
                latest = locations.get(size - 1)  # grab the newest fix in the batch
                if latest is not None:
                    engine._record_location(
                        latest.getLatitude(),
                        latest.getLongitude(),
                    )

            @java_method("(Ljava/lang/String;)V")
            def onProviderEnabled(self, provider: str) -> None:
                """log when a location provider turns back on."""
                engine._on_status("provider-enabled", str(provider))

            @java_method("(Ljava/lang/String;)V")
            def onProviderDisabled(self, provider: str) -> None:
                """log when a location provider is disabled."""
                engine._on_status("provider-disabled", str(provider))

            @java_method("(Ljava/lang/String;ILandroid/os/Bundle;)V")
            def onStatusChanged(self, provider: str, status: int, extras) -> None:
                """log legacy provider status updates."""
                engine._on_status("status", f"{provider}: {status}")

            @java_method("(I)V")
            def onFlushComplete(self, request_code: int) -> None:
                """no-op handler for android 12+ flush completion callback."""
                logging.debug("[GpsEngine] Flush complete: %s", request_code)

        return _AndroidLocationListener()

    def _seed_last_known_location(self, lm, LocationManager) -> None:
        """
        log enabled providers and try to grab a cached fix so we don't start empty.

        args: lm(LocationManager service), LocationManager(java class)
        """
        try:
            enabled = lm.getProviders(True)
            provider_names = [enabled.get(i) for i in range(enabled.size())]
            logging.info("[GpsEngine] Enabled Android location providers: %s", provider_names)

            for provider in (
                    LocationManager.GPS_PROVIDER,
                    LocationManager.NETWORK_PROVIDER,
                    LocationManager.PASSIVE_PROVIDER,
            ):
                loc = lm.getLastKnownLocation(provider)
                if loc is not None:
                    logging.info("[GpsEngine] Seeded last known location from %s.", provider)
                    self._record_location(loc.getLatitude(), loc.getLongitude())
                    return

            logging.info("[GpsEngine] No cached last known location available.")
        except Exception as error:
            logging.warning("[GpsEngine] Could not query last known location: %s", error)

    def _request_permissions_and_start(self) -> None:
        """check/request android location permissions on the main thread, then start GPS."""
        with self._lock:
            if self._stopped:
                return

        if platform != "android":
            logging.error(
                "[GpsEngine] Android LocationManager is unavailable on this platform (%s).",
                platform,
            )
            self._fix_event.set()
            return

        try:
            from android.permissions import (  # type: ignore
                Permission,
                check_permission,
                request_permissions,
            )

            fine_granted = check_permission(Permission.ACCESS_FINE_LOCATION)
            coarse_granted = check_permission(Permission.ACCESS_COARSE_LOCATION)
            logging.info(
                "[GpsEngine] Permissions status — fine: %s, coarse: %s",
                fine_granted,
                coarse_granted,
            )

            if fine_granted or coarse_granted:
                _run_on_main_then_ui(self._start_hardware_stream)
                return

            location_perms = [
                Permission.ACCESS_FINE_LOCATION,
                Permission.ACCESS_COARSE_LOCATION,
            ]

            def _on_permissions_result(permissions, grants) -> None:
                """start GPS if user granted either location permission, else unblock waiting callers."""
                granted_map = dict(zip(permissions, grants))
                logging.info("[GpsEngine] Permission prompt result: %s", granted_map)
                if any(granted_map.get(perm, False) for perm in location_perms):
                    _run_on_main_then_ui(self._start_hardware_stream)
                else:
                    logging.error("[GpsEngine] Location permission denied by user.")
                    self._fix_event.set()

            request_permissions(location_perms, _on_permissions_result)

        except Exception as error:
            logging.error("[GpsEngine] Failed to request Android permissions: %s", error)
            self._fix_event.set()

    def _start_hardware_stream(self, looper=None) -> None:
        """register our LocationListener with android's LocationManager."""
        with self._lock:
            if self._stopped or self._gps_active:
                return

        self._acquire_wake_lock()

        try:
            from jnius import autoclass  # type: ignore

            Context = autoclass("android.content.Context")
            LocationManager = autoclass("android.location.LocationManager")
            Looper = autoclass("android.os.Looper")

            context = self._get_android_context()
            if not context:
                raise RuntimeError("Android context is unavailable")

            lm = context.getSystemService(Context.LOCATION_SERVICE)
            self._seed_last_known_location(lm, LocationManager)

            listener = self._build_android_listener()
            target_looper = looper if looper is not None else Looper.getMainLooper()

            registered_providers = []
            for provider in (
                    LocationManager.GPS_PROVIDER,
                    LocationManager.NETWORK_PROVIDER,
            ):
                if lm.isProviderEnabled(provider):
                    lm.requestLocationUpdates(
                        provider,
                        int(self._min_time_ms),
                        float(self._min_distance_m),
                        listener,
                        target_looper,
                    )
                    registered_providers.append(str(provider))

            if not registered_providers:
                logging.warning("[GpsEngine] No enabled GPS/network location providers found.")

            with self._lock:
                self._location_manager = lm
                self._listener = listener
                self._gps_active = True

            logging.info(
                "[GpsEngine] GPS hardware stream started (providers: %s).",
                registered_providers,
            )
        except Exception as error:
            logging.error("[GpsEngine] Failed to start GPS stream: %s", error)
            self._release_wake_lock()
            self._fix_event.set()

    def run_blocking(self) -> None:
        """run the GPS listener on the current thread's android looper for foreground services."""
        from jnius import autoclass  # type: ignore

        Looper = autoclass("android.os.Looper")
        if Looper.myLooper() is None:
            Looper.prepare()

        self._start_hardware_stream(looper=Looper.myLooper())
        try:
            Looper.loop()
        finally:
            self.stop_stream()

    def _record_location(self, lat, lon) -> None:
        """
        validate and save the latest coordinates, fire on_location if set, then wake up any waiting poll.

        args: lat(float), lon(float)
        """
        if lat is None or lon is None:
            return

        try:
            coords = (float(lat), float(lon))
        except (TypeError, ValueError) as error:
            logging.error("[GpsEngine] Invalid coordinate values received: %s", error)
            return

        logging.info("[GpsEngine] Raw GPS fix received: %s, %s", coords[0], coords[1])
        with self._lock:
            self._location = coords
        self._fix_event.set()

        if self._on_location is not None:
            try:
                self._on_location(coords[0], coords[1])
            except Exception as error:
                logging.error("[GpsEngine] on_location callback error: %s", error)

    def _on_status(self, stype: str, status: str) -> None:
        """
        log GPS provider status changes.

        args: stype(str), status(str)
        """
        logging.info("[GpsEngine] GPS status [%s]: %s", stype, status)

    def get_user_lat_long(self, timeout: float | None = None) -> tuple[float, float] | None:
        """
        find user's location from cached android GPS updates.
        if we don't have a fix yet, wait up to timeout seconds for the cold start.

        args: timeout(float | None)

        returns: `(latitude, longitude)` tuple, or None
        """
        with self._lock:
            if self._location is not None:
                return self._location

        wait_seconds = self._fix_timeout if timeout is None else timeout
        if wait_seconds > 0 and not self._stopped:
            self._fix_event.wait(timeout=wait_seconds)

        with self._lock:
            return self._location

    def stop_stream(self) -> None:
        """stop active GPS listener and release the wake lock."""
        with self._lock:
            if self._stopped:
                return
            self._stopped = True
            should_stop = self._gps_active
            self._gps_active = False
            lm = self._location_manager
            listener = self._listener
            self._location_manager = None
            self._listener = None

        self._fix_event.set()

        def _stop() -> None:
            try:
                if should_stop and lm is not None and listener is not None:
                    lm.removeUpdates(listener)
                    logging.info("[GpsEngine] GPS hardware stream stopped.")
            except Exception as error:
                logging.error("[GpsEngine] Failed to stop GPS stream: %s", error)
            finally:
                self._release_wake_lock()

        if self._service_mode:
            _stop()
        elif should_stop and lm is not None and listener is not None:
            _run_on_main_then_ui(_stop)
        else:
            Clock.schedule_once(lambda _dt: self._release_wake_lock(), 0)

    def __enter__(self) -> "GpsEngine":
        """support using GpsEngine in a `with` block."""
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        """clean up GPS stream and wake lock when leaving a `with` block."""
        self.stop_stream()

    def __del__(self) -> None:
        """backup cleanup in case stop_stream() was never called."""
        try:
            self.stop_stream()
        except Exception:
            pass


if __name__ == "__main__":
    with GpsEngine() as engine:
        engine.lat_long_test()