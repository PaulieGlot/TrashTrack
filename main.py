
from kivy import app
from kivy.app import App
from kivy.uix.gridlayout import GridLayout
from kivy.uix.popup import Popup
from kivy.uix.screenmanager import Screen, ScreenManager
from kivy.lang import Builder
from kivy.uix.label import Label
from utils.gps_engine import GpsEngine
from utils.geocoder_engine import GeocoderEngine

try:
    from android.permissions import request_permissions, Permission
    HAS_ANDROID_API = True
except ImportError:
    HAS_ANDROID_API = False

Builder.load_file("high_level_rpt.kv")
Builder.load_file("low_level_rpt.kv")
Builder.load_file("user_login.kv")


class AppGrid(GridLayout):
    """the application content class."""
    pass


class ExitPopup(Popup):
    """an exit confirmation popup."""
    pass


class HighLevelReportScreen(Screen):
    pass

class LowLevelReportScreen(Screen):
    pass

class UserScreen(Screen):
    pass


class TrashTrackApp(App):
    """the root application class."""
    
    def on_start(self) -> None:
        """handles the application launch sequence and permissions. distinguishes android environment from desktop emulation"""
        self.engine = None
        
        if HAS_ANDROID_API:
            request_permissions(
                [Permission.ACCESS_FINE_LOCATION, Permission.ACCESS_COARSE_LOCATION],
                self._permission_callback
            )
            self.engine = GpsEngine()
        else:
            self.engine = GeocoderEngine()

    def _permission_callback(self, permissions: list, grants: list[bool]) -> None:
        """callback triggered by android after the user interacts with the permission dialog."""
        if all(grants):
            print("[TrashTrackApp] Location permissions approved. Instantiating GpsEngine.")
            gps_instance = GpsEngine()
            gps_instance.start_stream()
            self.engine = gps_instance
        else:
            self.update_ui_label("Location Permission Denied.\nEnable it in App Info settings.")

    def build(self):
        self.sm = ScreenManager()

        # Main screen
        main_screen = Screen(name="main")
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

    def update_ui_label(self, text: str) -> None:
        """safely modify the main_label text field."""
        try:
            main_screen = self.sm.get_screen("main")
            if main_screen.children:
                app_grid = main_screen.children[0]
                app_grid.ids.main_label.text = text
        except Exception as e:
            print(f"UI update failed: {e}")

    def btn_start(self) -> None:
        """defines the behavior of the start button using the live GPS engine."""
        if self.engine is None:
            self.update_ui_label("GPS Engine not initialized.\nChecking hardware permissions...")
            if HAS_ANDROID_API:
                request_permissions([Permission.ACCESS_FINE_LOCATION], self._permission_callback)
            return

        lat_long = self.engine.get_user_lat_long()

        if lat_long is None:    
            self.update_ui_label("Location unavailable\n(Waiting for GPS satellite lock...)")
        else:
            lat, long = lat_long
            self.update_ui_label(
                f"Latitude: {lat:.4f}\n"
                f"Longitude: {long:.4f}"
            )

    def show_coming_soon(self, feature):
        popup = Popup(
            title="Coming Soon",
            content=Label(
                text=f"{feature} is currently under development."
            ),
            size_hint=(0.7, 0.4)
        )
        popup.open()

    def btn_exit(self) -> None:
        """defines the behavior of the exit button."""
        popup = ExitPopup()
        popup.open()

    def btn_lowlevelrpt(self):
        self.sm.current = "lowlevelrpt"

    def btn_highlevelrpt(self) -> None:
        """navigates to the High Level Report screen."""
        self.sm.current = "high_level_rpt"

    def on_stop(self) -> None:
        """safely stops hardware tracking streams when the user exits the app."""
        self.engine.stop_stream()

    def btn_userlogin(self):
        on_release: app.sm.current = "userlogin"


if __name__ == "__main__":
    TrashTrackApp().run()