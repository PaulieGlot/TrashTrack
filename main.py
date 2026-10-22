from kivy.app import App
from kivy.uix.gridlayout import GridLayout
from kivy.uix.popup import Popup
from kivy.uix.label import Label
from utils.geocoder_engine import GeocoderEngine
from kivy.app import Builder

class AppGrid(GridLayout):
    """the application content class."""
    def btn_start(self) -> None:
        """defines the behavior of the start button."""
        engine = GeocoderEngine()
        lat_long = engine.get_user_lat_long()

        if lat_long is None:
            self.ids.main_label.text = "Location unavailable"
        else:
            lat, long = lat_long
            self.ids.main_label.text = (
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
        popup.open(self)


class ExitPopup(Popup):
    """an exit confirmation popup."""
    pass


class TrashTrackApp(App):
    """the root application class."""

    def build(self) -> AppGrid:
        """builds and launches the application."""
        self.layout = AppGrid()
        return self.layout


if __name__ == '__main__':
    TrashTrackApp().run()

# class GpsApp(App):
#    def build(self):
#       self.label = Label(text="Initializing GPS...")
#        return self.label
#
#    def on_start(self):
#        if platform == 'android':
#            from android.permissions import request_permissions, Permission
#            request_permissions([Permission.ACCESS_FINE_LOCATION, Permission.ACCESS_COARSE_LOCATION])
#        
#        try:
#            gps.configure(on_location=self.on_location, on_status=self.on_status)
#            gps.start(minTime=1000, minDistance=1)
#        except NotImplementedError:
#            self.label.text = "GPS not available on this platform"
#
#    @mainthread
#    def on_location(self, **kwargs):
#        lat = kwargs.get('lat', 'Unknown')
#        lon = kwargs.get('lon', 'Unknown')
#        self.label.text = f"Lat: {lat}\nLon: {lon}"
#
#    @mainthread
#    def on_status(self, stype, status):
#        pass
#
#   def on_pause(self):
#        gps.stop()
#        return True
#
#    def on_resume(self):
#        gps.start(minTime=1000, minDistance=1)
#
