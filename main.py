
from kivy import app
from kivy.app import App
from kivy.uix.gridlayout import GridLayout
from kivy.uix.popup import Popup
from kivy.uix.screenmanager import Screen, ScreenManager
from kivy.lang import Builder
from kivy.uix.label import Label

from utils.geocoder_engine import GeocoderEngine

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
    def check_login(self):
        username = self.ids.username_input.text
        password = self.ids.password_input.text

        if username == "admin" and password == "trash123":
            self.ids.login_message.text = "Login successful!"
            self.manager.current = "main"
        else:
            self.ids.login_message.text = "Incorrect username or password."


class TrashTrackApp(App):
    """the root application class."""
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

    def btn_start(self) -> None:
        """defines the behavior of the start button."""
        engine = GeocoderEngine()
        lat_long = engine.get_user_lat_long()

        main_screen = self.sm.get_screen("main")
        app_grid = main_screen.children[0]

        if lat_long is None:
            app_grid.ids.main_label.text = "Location unavailable"
        else:
            lat, long = lat_long
            app_grid.ids.main_label.text = (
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
        self.sm.current = "low_level_rpt"

    def btn_highlevelrpt(self):
        self.sm.current = "high_level_rpt"

    def btn_userlogin(self):
        self.sm.current = "user_login"


    #def btn_lowlevelrpt(self):
    #    on_release: app.sm.current = "lowlevelrpt"
    #
    #def btn_highlevelrpt(self):
    #    on_release: app.sm.current = "highlevelrpt"
    #
    #def btn_userlogin(self):
    #    on_release: app.sm.current = "userlogin"


if __name__ == "__main__":
    TrashTrackApp().run()
