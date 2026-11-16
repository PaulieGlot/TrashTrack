import os
import sys
from pathlib import Path

os.environ.setdefault("KIVY_NO_ARGS", "1")
os.environ.setdefault("KIVY_WINDOW", "sdl2")

from kivy.config import Config
Config.set("input", "mtdev", "disable")
Config.set("input", "hidinput", "disable")
Config.set("input", "mouse", "mouse,disable_on_activity")

from kivymd.app import MDApp

from kivy.uix.gridlayout import GridLayout
from kivy.uix.popup import Popup
from kivy.uix.screenmanager import Screen, ScreenManager
from kivy.lang import Builder
from kivy.uix.label import Label
from kivy.clock import Clock
from kivy.core.image import Image as CoreImage

from dotenv import load_dotenv
import requests
from threading import Thread
from io import BytesIO

from client_side.utils.geocoder_engine import GeocoderEngine
from uuid import UUID

import logging

load_dotenv()

# find mongodb uri in .env file, if not found, use test database for pytest
MONGO_URI = os.getenv("MONGO_URI")
if not MONGO_URI:
    if "pytest" in sys.modules:
        MONGO_URI = "mongodb://localhost:27017/test_db"
    else:
        raise ValueError("MONGO_URI is missing from .env")

# where the API is running, default to localhost if not specified in .env
API_URL = os.getenv("API_URL", "http://127.0.0.1:8000")

# loading and building the Kivy UI files
BASE_DIR = Path(__file__).resolve().parent
KV_DIR = BASE_DIR / "kv"
KV_FILES = [
    "trashtrack.kv",
    "popups.kv",
    "high_level_rpt.kv",
    "low_level_rpt.kv",
    "user_login.kv",
]
for file in KV_FILES:
    Builder.load_file(str(KV_DIR / file))


TESTING_USER_ID_BOB = UUID("a60fa6b9-bce1-4800-a5dc-088a48e62511")


class AppGrid(GridLayout):
    """the application content class."""
    pass


class ExitPopup(Popup):
    """an exit confirmation popup."""
    pass


class MainScreen(Screen):
    """The main application screen."""
    pass


class HighLevelReportScreen(Screen):
    pass


class LowLevelReportScreen(Screen):

    def on_enter(self) -> None:
        self.load_username()
        self.load_plot()

    def load_plot(self) -> None:
        # Run the API request in a background thread
        Thread(
            target=self.fetch_plot,
            daemon=True
        ).start()

    def fetch_plot(self) -> None:
        # Send a request to the FastAPI endpoint to get the plot image
        try:
            response = requests.get(
                f"{API_URL}/plot/{TESTING_USER_ID_BOB}",
                timeout=15
            )

            response.raise_for_status()
            image_data = response.content

            # Send image to Kivy's main thread
            Clock.schedule_once(
                lambda dt: self.display_plot(image_data)
            )

        except requests.RequestException as error:
            # Save error message before scheduling callback
            error_message = str(error)

            Clock.schedule_once(
                lambda dt: self.show_plot_error(error_message)
            )

    def display_plot(self, image_data) -> None:
        # Displaying the raw PNG inside of Kivy widget
        image = CoreImage(
            BytesIO(image_data),
            ext="png"
        )
        self.ids.graph_image.texture = image.texture
        self.ids.graph_status.text = "Report loaded successfully!"

    def show_plot_error(self, error) -> None:
        # Display an error message in the Kivy widget if you can't connect to the FastAPI server or if the request fails
        self.ids.graph_status.text = (
            "Unable to load graph. Check FastAPI connection."
        )
        logging.error("Graph error: %s", error)

    def load_username(self) -> None:
        # Run the API request in a background thread
        Thread(
            target=self.fetch_username,
            daemon=True
        ).start()

    def fetch_username(self) -> None:
        # Send a request to the FastAPI endpoint to get the username
        try:
            response = requests.get(
                f"{API_URL}/names/{TESTING_USER_ID_BOB}",
                timeout=15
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

    def display_username(self, username) -> None:
        # Display the username in the widget
        self.ids.title_label.text = f"{username}'s legacy"

    def show_username_error(self, error) -> None:
        # Display an error message if you can't connect to the FastAPI server
        self.ids.title_label.text = "User: Unavailable"
        logging.error("Username error: %s", error)


class UserScreen(Screen):

    #check and validate user login credentials
    def check_login(self) -> None:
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

        # Temporary demonstration credentials
        if username == "admin" and password == "trash123":
            self.ids.login_message.text = "Login successful!"
            self.manager.current = "main"
        else:
            self.ids.login_message.text = "Incorrect username or password."

class TrashTrackApp(MDApp):
    """the root application class."""

    def build(self) -> ScreenManager:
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

        return self.sm

    # for features that are not yet implemented, show a "coming soon" popup
    def show_coming_soon(self, feature) -> None:
        popup = Popup(
            title="Coming Soon",
            content=Label(
                text=f"{feature} is currently under development."
            ),
            size_hint=(0.7, 0.4)
        )
        popup.open()

    #building out the exit button, low level report button, high level report button, user login button, and download geojson button
    def btn_exit(self) -> None:
        """defines the behavior of the exit button."""

        popup = ExitPopup()
        popup.open()

    def btn_lowlevelrpt(self) -> None:
        self.sm.current = "low_level_rpt"

    def btn_highlevelrpt(self) -> None:
        self.sm.current = "high_level_rpt"

    def btn_userlogin(self) -> None:
        self.sm.current = "user_login"

    def btn_download_geojson(self) -> None:
        """Start downloading the GeoJSON file in a background thread."""

        Thread(
            target=self.download_geojson,
            daemon=True
        ).start()

    def download_geojson(self) -> None:
        """Download GeoJSON data from FastAPI and save it locally."""

        try:
            response = requests.get(
                f"{API_URL}/geojson",
                timeout=30
            )

            response.raise_for_status()

            # Save the downloaded file to the client's machine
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

            # for any GeoJson errors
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

    # start tracking buttons
    def btn_start(self) -> None:
        """defines the behavior of the start button."""

        # Run location retrieval and upload in a background thread
        Thread(
            target=self.capture_and_upload_walk,
            daemon=True
        ).start()

    def capture_and_upload_walk(self) -> None:
        """Capture one GPS coordinate and upload it as a walk."""

        try:
            engine = GeocoderEngine()
            lat_long = engine.get_user_lat_long()

            if lat_long is None:
                Clock.schedule_once(
                    lambda dt: self.update_main_label(
                        "Location unavailable"
                    )
                )
                return

            latitude, longitude = lat_long

            # Create the walk payload
            walk_data = {
                "walk_creator_id": str(TESTING_USER_ID_BOB),
                "walk_coords": [
                    [longitude, latitude]
                ],
                "walk_weight_oz": 16.0
            }

            logging.info("Latitude:", latitude)
            logging.info("Longitude:", longitude)

            # Send the walk to the FastAPI endpoint
            response = requests.post(
                f"{API_URL}/walks",
                json=walk_data,
                timeout=15
            )

            response.raise_for_status()

            logging.info("Walk uploaded successfully!")
            logging.info("Server response:", response.json())

            Clock.schedule_once(
                lambda dt: self.update_main_label(
                    "Walk uploaded successfully!"
                )
            )

        #if there is an error with the starting walk 
        except requests.RequestException as error:
            logging.info("Walk upload error: %s", error)

            Clock.schedule_once(
                lambda dt: self.update_main_label(
                    "Unable to upload walk. Check FastAPI connection."
                )
            )

        except Exception as error:
            logging.error("Location error: %s", error)

            Clock.schedule_once(
                lambda dt: self.update_main_label(
                    "Unable to retrieve location."
                )
            )

    def update_main_label(self, message) -> None:
        app_grid = self.sm.get_screen("main").children[0]

        app_grid.ids.main_label.text = message


if __name__ == "__main__":
    TrashTrackApp().run()