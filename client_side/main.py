import os
import json
from pathlib import Path
import logging

os.environ.setdefault("KIVY_NO_ARGS", "1")
os.environ.setdefault("KIVY_WINDOW", "sdl2")

from kivymd.app import MDApp

from kivy.uix.gridlayout import GridLayout
from kivy.uix.popup import Popup
from kivy.uix.screenmanager import Screen, ScreenManager
from kivy.lang import Builder
from kivy.uix.label import Label
from kivy.clock import Clock
from kivy.core.image import Image as CoreImage
from kivy.core.window import Window
from kivy.utils import platform
from kivy.core.image import Image as CoreImage
from kivy.core.text import LabelBase
from kivy.core.window import Window


from dotenv import load_dotenv
import certifi
import requests
from threading import Thread, Event
from io import BytesIO

from utils.gps_engine import GpsEngine

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / "config.env")

API_URL = os.getenv("API_URL", "https://trashtrack-ro1h.onrender.com").rstrip("/")
REQUEST_TIMEOUT = 60

http_session = requests.Session()
http_session.verify = certifi.where()

KV_DIR = BASE_DIR / "kv"
KV_FILES = [
    "trashtrack.kv",
    "popups.kv",
    "high_level_rpt.kv",
    "low_level_rpt.kv",
    "user_login.kv",
    "create_account.kv",
]

LOCATION_ENGINE_DELAY_SECONDS = 30


def set_android_immersive_fullscreen() -> None:
    """Hide Android status & navigation bars natively without resetting SDL2's OpenGL surface."""
    if platform != "android":
        return

    from jnius import autoclass
    from android.runnable import run_on_ui_thread

    @run_on_ui_thread
    def _apply_immersive():
        PythonActivity = autoclass("org.kivy.android.PythonActivity")
        View = autoclass("android.view.View")
        VERSION = autoclass("android.os.Build$VERSION")

        activity = PythonActivity.mActivity
        if not activity:
            return
        window = activity.getWindow()
        decor_view = window.getDecorView()

        if VERSION.SDK_INT >= 30:
            WindowInsets = autoclass("android.view.WindowInsets$Type")
            WindowInsetsController = autoclass("android.view.WindowInsetsController")
            controller = window.getInsetsController()
            if controller:
                controller.hide(WindowInsets.statusBars() | WindowInsets.navigationBars())
                controller.setSystemBarsBehavior(
                    WindowInsetsController.BEHAVIOR_SHOW_TRANSIENT_BARS_BY_SWIPE
                )
        else:
            flags = (
                    View.SYSTEM_UI_FLAG_LAYOUT_STABLE
                    | View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION
                    | View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN
                    | View.SYSTEM_UI_FLAG_HIDE_NAVIGATION
                    | View.SYSTEM_UI_FLAG_FULLSCREEN
                    | View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY
            )
            decor_view.setSystemUiVisibility(flags)

    _apply_immersive()


class AppGrid(GridLayout):
    """application content class."""
    pass


class ExitPopup(Popup):
    """exit confirmation popup."""
    pass


class MainScreen(Screen):
    """main application screen."""
    pass


class HighLevelReportScreen(Screen):
    """screen presenting download option for high-level data."""
    pass


class LowLevelReportScreen(Screen):
    """screen presenting low-level reports on the user's own activity."""
    def on_enter(self) -> None:
        """called when manager.current switches to this screen"""
        self.load_username()
        self.load_plot()

    def load_plot(self) -> None:
        """fire up a thread for self.fetch_plot(), so that it does not disturb UI functionality."""
        Thread(
            target=self.fetch_plot,
            daemon=True
        ).start()

    def fetch_plot(self) -> None:
        """
        try to fetch user's low-level report plot and load it into the screen.

        raises: HTTPError
        """
        try:
            app_instance = MDApp.get_running_app()
            headers = app_instance.get_auth_headers()

            response = http_session.get(
                f"{API_URL}/plot",
                headers=headers,
                timeout=REQUEST_TIMEOUT
            )

            response.raise_for_status()
            image_data = response.content

            Clock.schedule_once(
                lambda dt: self.display_plot(image_data)
            )

        except requests.RequestException as error:
            error_message = str(error)
            Clock.schedule_once(
                lambda dt: self.show_plot_error(error_message)
            )

    def display_plot(self, image_data: bytes) -> None:
        """
        load plot from png format into graph space on screen.

        args: image_data()
        """
        image = CoreImage(
            BytesIO(image_data),
            ext="png"
        )
        self.ids.graph_image.texture = image.texture
        self.ids.graph_status.text = "Report loaded successfully!"

    def show_plot_error(self, error: str) -> None:
        """
        write error message to screen if plot cannot be loaded.

        args: error(str)
        """
        self.ids.graph_status.text = (
            "Unable to load graph. Check FastAPI connection or login status."
        )
        logging.error("Graph error: %s", error)

    def load_username(self) -> None:
        """fire up a thread for self.fetch_username(), so that it does not disturb UI functionality."""
        Thread(
            target=self.fetch_username,
            daemon=True
        ).start()

    def fetch_username(self) -> None:
        """
        fetch the user's display name from the server

        raises: HTTPError
        """
        try:
            app_instance = MDApp.get_running_app()
            headers = app_instance.get_auth_headers()

            response = http_session.get(
                f"{API_URL}/users/me",
                headers=headers,
                timeout=REQUEST_TIMEOUT
            )

            response.raise_for_status()
            username = response.json()["user_name"]

            Clock.schedule_once(
                lambda dt: self.display_username(username)
            )

        except (requests.RequestException, KeyError, ValueError) as error:
            error_message = str(error)
            Clock.schedule_once(
                lambda dt: self.show_username_error(error_message)
            )

    def display_username(self, username: str) -> None:
        """
        write user's display name in title label for plot.

        args: username(str)
        """
        self.ids.title_label.text = f"{username.capitalize()}'s legacy"

    def show_username_error(self, error: str) -> None:
        """
        write error message to title label if username could not be found.

        args: error(str)
        """
        self.ids.title_label.text = "User: Unavailable"
        logging.error("Username error: %s", error)


class UserScreen(Screen):
    """user login screen."""

    def check_login(self) -> None:
        """locally check login screen before making an API call."""
        username = self.ids.username_input.text.strip()
        password = self.ids.password_input.text

        if not username and not password.strip():
            self.ids.login_message.text = "Please enter your username and password."
            return

        if not username:
            self.ids.login_message.text = "Please enter your username."
            return

        if not password.strip():
            self.ids.login_message.text = "Please enter your password."
            return

        self.ids.login_message.text = "Signing in..."

        self.try_auth(username, password)

    def try_auth(self, username: str, password: str):
        """fire up a thread for self.authenticate_user(), so that it does not disturb UI functionality.

        args: username(str), password(str)
        """
        Thread(
            target=self.authenticate_user,
            args=(username, password),
            daemon=True
        ).start()

    def open_create_account(self) -> None:
        """switch to create_account screen."""
        self.manager.current = "create_account"

    def authenticate_user(self, username: str, password: str) -> None:
        """
        make API call to authenticate user credentials.

        args: username(str), password(str)

        raises: HTTPError
        """
        try:
            response = http_session.post(
                f"{API_URL}/login",
                data={"username": username, "password": password},
                timeout=REQUEST_TIMEOUT
            )

            response.raise_for_status()
            data = response.json()
            token = data.get("access_token")

            app_instance = MDApp.get_running_app()
            app_instance.save_token(token)

            Clock.schedule_once(lambda dt: self.on_login_success())

        except requests.RequestException as error:
            logging.error("Login connection error: %s", error)
            Clock.schedule_once(lambda dt: self.on_login_failure("Incorrect username/password or server offline."))

    def on_login_success(self) -> None:
        """write success message and switch to main screen."""
        self.ids.login_message.text = "Login successful!"
        self.manager.current = "main"

    def on_login_failure(self, message: str) -> None:
        """
        write an error message to the login screen.

        args: message(str)
        """
        self.ids.login_message.text = message

class CreateAccountScreen(Screen):
    """account creation screen."""

    def register_user(self) -> None:
        """locally check account creation screen before making an API call."""

        username = self.ids.new_username.text.strip()
        password = self.ids.new_password.text
        confirm_password = self.ids.confirm_password.text

        if not username:
            self.ids.registration_message.text = "Please enter a username."
            return

        if len(username) > 30:
            self.ids.registration_message.text = "Username must be 30 characters or fewer."
            return

        if not password:
            self.ids.registration_message.text = "Please enter a password."
            return

        if len(password) < 8:
            self.ids.registration_message.text = "Password must be at least 8 characters."
            return

        if len(password) > 128:
            self.ids.registration_message.text = "Password must be 128 characters or fewer."
            return

        if not confirm_password:
            self.ids.registration_message.text = "Please confirm your password."
            return

        if password != confirm_password:
            self.ids.registration_message.text = "Passwords do not match."
            return

        self.ids.registration_message.text = "Creating your account..."
        self.try_create(username, password)

    def try_create(self, username: str, password: str) -> None:
        """
        fire up a thread for self.create_account(), so that it does not disturb UI functionality.

        args: username(str), password(str)
        """
        Thread(
            target=self.create_account,
            args=(username, password),
            daemon=True
        ).start()

    def create_account(self, username: str, password: str) -> None:
        """
        makes API call to create account

        args: username(str), password(str)

        raises: HTTPError
        """
        try:
            response = http_session.post(
                f"{API_URL}/users",
                json={
                    "user_name": username,
                    "password": password
                },
                timeout=REQUEST_TIMEOUT
            )

            response.raise_for_status()

            Clock.schedule_once(
                lambda dt: self.on_registration_success()
            )

        except requests.RequestException as error:
            logging.error("Registration request failed: %s", error)

            if (
                    error.response is not None
                    and error.response.status_code == 409
            ):
                message = "That username is already taken."
            else:
                message = "Unable to create account. Please try again."

            Clock.schedule_once(
                lambda dt, msg=message: self.on_registration_failure(msg)
            )

    def on_registration_success(self) -> None:
        """write success message and clear password fields."""
        self.ids.registration_message.text = "Account created successfully!"
        self.ids.new_password.text = ""
        self.ids.confirm_password.text = ""

    def on_registration_failure(self, message: str) -> None:
        """
        write error message to account creation screen.

        args: message(str)
        """
        self.ids.registration_message.text = message

class WalkWeightPopup(Popup):
    """popup for the user to enter the weight of collected trash."""
    pass

class TrashTrackApp(MDApp):
    """root application class."""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.auth_token = None
        self.tracking = False
        self.walk_coords = []
        self.stop_event = Event()
        self.gps_thread = None
        self.weight_popup = None
        self.weight_input = None
        self._ui_ready = False

    # FIXME: this is really not a good way to store client's auth token. we can try and do better in future but for now we need it to work.
    # main issue with this - we simply store auth token in plain json file, which can be stolen or abused.
    # mobile deployment env will have a "keyring" utility that lets us handle auth tokens securely.

    def get_token_file_path(self) -> Path:
        """
        get path to file containing user's session token.

        returns: pathlib.Path
        """
        data_dir = Path(self.user_data_dir)
        data_dir.mkdir(parents=True, exist_ok=True)
        return data_dir / "session.json"

    def load_saved_token(self) -> None:
        """load user's saved session token from disk."""

        token_file = self.get_token_file_path()
        if token_file.exists():
            try:
                with open(token_file, "r") as f:
                    data = json.load(f)
                    self.auth_token = data.get("access_token")
                    logging.info("Loaded saved session token successfully.")
            except Exception as e:
                logging.error("Failed to load saved token: %s", e)
                self.auth_token = None

    def save_token(self, token: str) -> None:
        """save user's session token to disk."""

        self.auth_token = token
        token_file = self.get_token_file_path()
        try:
            with open(token_file, "w") as f:
                json.dump({"access_token": token}, f)
                logging.info("Session token saved successfully.")
        except Exception as e:
            logging.error("Failed to save token: %s", e)

    def clear_token(self) -> None:
        """clear user's session token and delete saved session file."""
        self.auth_token = None
        token_file = self.get_token_file_path()
        if token_file.exists():
            try:
                token_file.unlink()
            except Exception as e:
                logging.error("Failed to delete token file: %s", e)

    def get_auth_headers(self) -> dict[str, str]:
        """
        get auth headers for user's session token.

        returns: dict containing auth headers, or empty dict
        """
        if self.auth_token:
            return {"Authorization": f"Bearer {self.auth_token}"}
        return {}

    def on_start(self) -> None:
        """called when the app is loaded."""
        Window.bind(on_touch_down=self._guard_initial_touch)
        Clock.schedule_once(self._finalize_startup_render, 0.2)

        self.load_saved_token()
        if self.auth_token:
            Thread(target=self.verify_existing_token, daemon=True).start()

    def _finalize_startup_render(self, dt: float) -> None:
        """force initial frame draw, then hide system bars natively."""
        Window.update_viewport()
        if self.root:
            self.root.do_layout()
        Window.canvas.ask_update()

        set_android_immersive_fullscreen()

        self._ui_ready = True
        Window.unbind(on_touch_down=self._guard_initial_touch)

    def _guard_initial_touch(self, window, touch) -> bool:
        """swallow stray touches before first frame finishes drawing."""
        if not self._ui_ready:
            return True
        return False

    def on_pause(self) -> bool:
        """keep app alive when screen is locked or app moves to background."""
        return True

    def on_resume(self) -> bool:
        """re-hide system bars when returning to app."""
        Clock.schedule_once(lambda dt: set_android_immersive_fullscreen(), 0.1)
        return True

    def verify_existing_token(self) -> None:
        """ensure stored token is still working"""
        try:
            headers = self.get_auth_headers()
            response = http_session.get(
                f"{API_URL}/users/me",
                headers=headers,
                timeout=REQUEST_TIMEOUT
            )
            if response.status_code == 200:
                Clock.schedule_once(lambda dt: setattr(self.sm, 'current', 'main'))
            elif response.status_code == 401:
                self.clear_token()
        except Exception:
            # Offline or server unreachable, maintain state gracefully
            pass

    def build(self) -> ScreenManager:
        """
        build the application.

        returns: ScreenManager
        """

        font_path = str(BASE_DIR / "assets" / "fonts" / "SpaceGrotesk-SemiBold.ttf")

        LabelBase.register(name="Roboto", fn_regular=font_path)

        for style_name, style_cfg in self.theme_cls.font_styles.items():
            if isinstance(style_cfg, dict):
                for role_cfg in style_cfg.values():
                    if isinstance(role_cfg, dict) and "font-name" in role_cfg:
                        role_cfg["font-name"] = "Roboto"
            elif isinstance(style_cfg, list) and len(style_cfg) > 0:
                style_cfg[0] = "Roboto"


        for file in KV_FILES:
            Builder.load_file(str(KV_DIR / file))

        self.sm = ScreenManager()

        # Main screen
        main_screen = MainScreen(name="main")
        main_screen.add_widget(AppGrid())
        self.sm.add_widget(main_screen)

        # High Level Reports screen
        report_screen = HighLevelReportScreen(name="high_level_rpt")
        self.sm.add_widget(report_screen)

        # Low Level Reports screen
        low_level_report_screen = LowLevelReportScreen(name="low_level_rpt")
        self.sm.add_widget(low_level_report_screen)

        # User screen
        user_screen = UserScreen(name="user_login")
        self.sm.add_widget(user_screen)

        # Create Account screen
        create_account_screen = CreateAccountScreen(name="create_account")
        self.sm.add_widget(create_account_screen)

        return self.sm

    def show_coming_soon(self, feature: str) -> None:
        """
        display a popup for an unimplemented feature.

        args: feature(str)
        """
        popup = Popup(
            title="Coming Soon",
            content=Label(
                text=f"{feature} is currently under development."
            ),
            size_hint=(0.7, 0.4)
        )
        popup.open()

    def btn_exit(self) -> None:
        """called when pressing this navbar button."""
        popup = ExitPopup()
        popup.open()

    def btn_lowlevelrpt(self) -> None:
        """called when pressing this navbar button."""
        self.sm.current = "low_level_rpt"

    def btn_highlevelrpt(self) -> None:
        """called when pressing this navbar button."""
        self.sm.current = "high_level_rpt"

    def btn_userlogin(self) -> None:
        """called when pressing this navbar button."""
        self.sm.current = "user_login"

    def btn_logout(self) -> None:
        """clear user's session token and return to login screen."""
        self.clear_token()
        self.sm.current = "user_login"

    def btn_download_geojson(self) -> None:
        """fire up a thread for self.download_geojson() so it does not disturb ui functionality"""
        self.update_main_label("Downloading GeoJSON...")
        Thread(
            target=self.download_geojson,
            daemon=True
        ).start()

    def download_geojson(self) -> None:
        """
        make API call to download high-level data to disk in GeoJSON format.

        raises: HTTPError
        """
        try:
            response = http_session.get(
                f"{API_URL}/geojson",
                timeout=REQUEST_TIMEOUT
            )

            response.raise_for_status()

            if platform == "android":
                from android.storage import primary_external_storage_path
                download_path = Path(primary_external_storage_path()) / "Download"
            else:
                download_path = Path.home() / "Downloads"

            download_path.mkdir(
                parents=True,
                exist_ok=True
            )

            file_path = download_path / "trashtrack.geojson"

            with open(file_path, "wb") as geojson_file:
                geojson_file.write(response.content)

            Clock.schedule_once(
                lambda dt: self.update_main_label(
                    f"GeoJSON downloaded successfully! Saved to {file_path}"
                )
            )

        except requests.RequestException as error:
            logging.error("GeoJSON download error: %s", error)
            Clock.schedule_once(
                lambda dt: self.update_main_label(
                    "Unable to download GeoJSON. Check FastAPI connection."
                )
            )

        except OSError as error:
            logging.error("File save error: %s", error)
            Clock.schedule_once(
                lambda dt: self.update_main_label(
                    "Unable to save GeoJSON file."
                )
            )

    def _get_coords_file_path(self) -> Path:
        """
        get path to the shared jsonl file written by the foreground location service.

        returns: pathlib.Path
        """
        if platform == "android":
            from jnius import autoclass
            PythonActivity = autoclass("org.kivy.android.PythonActivity")
            files_dir = Path(PythonActivity.mActivity.getFilesDir().getAbsolutePath())
        else:
            files_dir = Path(self.user_data_dir)
        files_dir.mkdir(parents=True, exist_ok=True)
        return files_dir / "active_walk_coords.jsonl"

    def _clear_coords_file(self) -> None:
        """remove leftover coords from the previous walk before starting a new one."""
        coords_file = self._get_coords_file_path()
        if coords_file.exists():
            try:
                coords_file.unlink()
            except OSError as error:
                logging.warning("Unable to clear previous coords file: %s", error)

    def _load_coords_file(self) -> list[list[float]]:
        """
        read all coordinates recorded during the walk.

        returns: list of [longitude, latitude] pairs
        """
        coords_file = self._get_coords_file_path()
        if not coords_file.exists():
            return []
        coords = []
        try:
            with open(coords_file, "r", encoding="utf-8") as fh:
                for line in fh:
                    line = line.strip()
                    if not line:
                        continue
                    pair = json.loads(line)
                    if isinstance(pair, list) and len(pair) == 2:
                        coords.append([float(pair[0]), float(pair[1])])
        except (OSError, ValueError, TypeError) as error:
            logging.error("Failed to read recorded coords: %s", error)
        return coords

    def _begin_tracking_session(self) -> None:
        """start recording via foreground service on android, or GpsEngine elsewhere."""
        self.tracking = True
        self.walk_coords = []
        self.stop_event = Event()
        self._clear_coords_file()

        if platform == "android":
            from jnius import autoclass
            PythonActivity = autoclass("org.kivy.android.PythonActivity")
            Service = autoclass("org.test.trashtrack.ServiceLocationtracker")
            Service.start(PythonActivity.mActivity, "")
        else:
            self.gps_thread = Thread(
                target=self.capture_locations,
                daemon=True
            )
            self.gps_thread.start()

        self.update_main_label(
            "Tracking started..."
        )
        app_grid = self.sm.get_screen("main").children[0]
        app_grid.ids.start_tracking.text = "End Tracking"

    def btn_start(self) -> None:
        """check user auth and permissions, then start recording a walk."""

        if not self.auth_token:
            self.update_main_label(
                "You must log in before tracking a walk."
            )
            return

        if self.tracking:
            self.stop_tracking()
            return

        if platform == "android":
            from android.permissions import Permission, check_permission, request_permissions

            required = [
                Permission.ACCESS_FINE_LOCATION,
                Permission.ACCESS_COARSE_LOCATION,
            ]
            if hasattr(Permission, "POST_NOTIFICATIONS"):
                required.append(Permission.POST_NOTIFICATIONS)

            missing = [p for p in required if not check_permission(p)]
            if missing:
                def _on_perms(permissions, grants):
                    granted = dict(zip(permissions, grants))
                    has_location = (
                            granted.get(Permission.ACCESS_FINE_LOCATION, False)
                            or granted.get(Permission.ACCESS_COARSE_LOCATION, False)
                            or check_permission(Permission.ACCESS_FINE_LOCATION)
                            or check_permission(Permission.ACCESS_COARSE_LOCATION)
                    )
                    if has_location:
                        Clock.schedule_once(lambda _dt: self._begin_tracking_session(), 0)
                    else:
                        Clock.schedule_once(
                            lambda _dt: self.update_main_label(
                                "Location permission is required to track a walk."
                            ),
                            0,
                        )

                request_permissions(missing, _on_perms)
                return

        self._begin_tracking_session()


    def capture_locations(self) -> None:
        """poll user location until user stops walk"""
        with GpsEngine() as engine:
            while not self.stop_event.is_set():
                try:
                    lat_long = engine.get_user_lat_long()

                    if lat_long is not None:
                        latitude, longitude = lat_long
                        self.walk_coords.append([longitude, latitude])

                        logging.info(
                            "GPS location collected: %s, %s",
                            latitude,
                            longitude
                        )

                except Exception as error:
                    logging.error("GPS collection error: %s", error)

                self.stop_event.wait(LOCATION_ENGINE_DELAY_SECONDS)

    def stop_tracking(self) -> None:
        """end location tracking and begin save sequence."""

        self.tracking = False
        self.stop_event.set()

        if platform == "android":
            from jnius import autoclass
            PythonActivity = autoclass("org.kivy.android.PythonActivity")
            Service = autoclass("org.test.trashtrack.ServiceLocationtracker")
            Service.stop(PythonActivity.mActivity)
            self.walk_coords = self._load_coords_file()

        self.update_main_label(
            "Walk ended! Enter the weight you collected."
        )

        app_grid = self.sm.get_screen("main").children[0]
        app_grid.ids.start_tracking.text = "Start Tracking!"

        Thread(
            target=self.wait_for_gps,
            daemon=True
        ).start()

    def wait_for_gps(self) -> None:
        if self.gps_thread:
            self.gps_thread.join()

        Clock.schedule_once(
            lambda dt: self.show_weight_popup()
        )

    def show_weight_popup(self) -> None:
        """show popup to let user enter weight of collected trash."""
        self.weight_popup = WalkWeightPopup()
        self.weight_input = self.weight_popup.ids.weight_input
        self.weight_popup.open()

    def save_walk(self) -> None:
        """finish recording walk and upload to database."""

        weight_text = self.weight_input.text.strip()

        if not weight_text:
            self.weight_popup.ids.weight_error.text = "Please enter a weight."
            return

        try:
            weight = float(weight_text)

            if weight <= 0:
                self.weight_popup.ids.weight_error.text = (
                    "Weight must be greater than zero."
                )
                return

        except ValueError:
            self.weight_popup.ids.weight_error.text = (
                "Please enter a valid weight."
            )
            return

        if not self.walk_coords:
            self.update_main_label(
                "No GPS locations were collected. Walk not saved."
            )
            self.weight_popup.dismiss()
            return

        self.weight_popup.dismiss()
        self.update_main_label("Saving walk...")

        Thread(
            target=self.upload_walk,
            args=(weight,),
            daemon=True
        ).start()

    def upload_walk(self, weight_oz: float) -> None:
        """
        create and upload an entry for the last recorded walk.

        args: weight_oz(float)

        raises: HTTPError
        """
        walk_data = {
            "walk_coords": self.walk_coords,
            "walk_weight_oz": weight_oz
        }

        try:
            headers = self.get_auth_headers()
            response = http_session.post(
                f"{API_URL}/walks",
                json=walk_data,
                headers=headers,
                timeout=REQUEST_TIMEOUT
            )

            response.raise_for_status()

            logging.info("Walk uploaded successfully!")

            Clock.schedule_once(
                lambda dt: self.update_main_label(
                    f"Walk saved! You collected {weight_oz} ounces of trash!"
                )
            )

        except requests.RequestException as error:
            logging.error("Walk upload error: %s", error)

            Clock.schedule_once(
                lambda dt: self.update_main_label(
                    "Unable to save walk. Check FastAPI connection or token."
                )
            )

    def update_main_label(self, message: str) -> None:
        """
        write message to the main label.

        args: message(str)
        """
        app_grid = self.sm.get_screen("main").children[0]
        app_grid.ids.main_label.text = message


if __name__ == "__main__":
    TrashTrackApp().run()