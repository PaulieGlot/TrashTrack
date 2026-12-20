import json
import logging
import traceback
from pathlib import Path

from jnius import autoclass

SERVICE_NOTIFICATION_ID = 1001
CHANNEL_ID = "trashtrack_location"
COORDS_FILENAME = "active_walk_coords.jsonl"
LOCATION_UPDATE_INTERVAL_MS = 30000
LOCATION_UPDATE_MIN_DISTANCE_M = 0.0


def _log(msg: str, error: bool = False) -> None:
    """write straight to android logcat so messages never get swallowed by logger config."""
    try:
        Log = autoclass("android.util.Log")
        if error:
            Log.e("LocationService", msg)
        else:
            Log.i("LocationService", msg)
    except Exception:
        print(f"[LocationService] {msg}", flush=True)


def _promote_to_foreground(service) -> None:
    """keep the service alive with a persistent notification while the screen is locked."""
    Context = autoclass("android.content.Context")
    NotificationManager = autoclass("android.app.NotificationManager")
    NotificationChannel = autoclass("android.app.NotificationChannel")
    NotificationBuilder = autoclass("android.app.Notification$Builder")
    ServiceInfo = autoclass("android.content.pm.ServiceInfo")
    VERSION = autoclass("android.os.Build$VERSION")

    if VERSION.SDK_INT >= 26:
        notification_manager = service.getSystemService(Context.NOTIFICATION_SERVICE)
        channel = NotificationChannel(
            CHANNEL_ID,
            "TrashTrack Walk Tracking",
            NotificationManager.IMPORTANCE_LOW,
        )
        notification_manager.createNotificationChannel(channel)
        builder = NotificationBuilder(service, CHANNEL_ID)
    else:
        builder = NotificationBuilder(service)

    notification = (
        builder.setContentTitle("TrashTrack")
        .setContentText("Recording your walk...")
        .setSmallIcon(service.getApplicationInfo().icon)
        .setOngoing(True)
        .build()
    )

    if VERSION.SDK_INT >= 34:
        service.startForeground(
            SERVICE_NOTIFICATION_ID,
            notification,
            ServiceInfo.FOREGROUND_SERVICE_TYPE_LOCATION,
        )
    else:
        service.startForeground(SERVICE_NOTIFICATION_ID, notification)


def main() -> None:
    """thin android foreground service host that hands off GPS tracking to GpsEngine."""
    _log("service entry point reached")
    from utils.gps_engine import GpsEngine

    PythonService = autoclass("org.kivy.android.PythonService")
    service = PythonService.mService
    if service is None:
        _log("PythonService.mService is None", error=True)
        return

    service.setAutoRestartService(False)
    _log("promoting service to foreground...")
    _promote_to_foreground(service)
    _log("foreground promotion succeeded")

    files_dir = Path(service.getFilesDir().getAbsolutePath())
    files_dir.mkdir(parents=True, exist_ok=True)
    coords_file = files_dir / COORDS_FILENAME

    def append_coord(latitude: float, longitude: float) -> None:
        try:
            with open(coords_file, "a", encoding="utf-8") as fh:
                fh.write(json.dumps([float(longitude), float(latitude)]) + "\n")
                fh.flush()
            _log(f"recorded fix: {latitude}, {longitude}")
        except Exception as error:
            _log(f"failed to write coord: {error}", error=True)

    _log("starting GpsEngine in service mode...")
    engine = GpsEngine(
        keep_awake=True,
        min_time_ms=LOCATION_UPDATE_INTERVAL_MS,
        min_distance_m=LOCATION_UPDATE_MIN_DISTANCE_M,
        android_context=service,
        on_location=append_coord,
    )
    engine.run_blocking()


if __name__ == "__main__":
    try:
        main()
    except Exception:
        _log(traceback.format_exc(), error=True)