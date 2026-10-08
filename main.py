from kivy.app import App
from kivy.uix.gridlayout import GridLayout
from kivy.uix.popup import Popup
from kivy.uix.label import Label
from kivy.utils import platform
from kivy.clock import mainthread
from plyer import gps


class AppGrid(GridLayout):
    def btn_start(self):
        print("start!")
    def btn_exit(self):
        popup = ExitPopup()
        popup.open(self)


class ExitPopup(Popup):
    pass


class TrashTrackApp(App):
    def build(self):
        return AppGrid()


# if __name__ == "__main__":
#     TrashTrackApp().run()

class GpsApp(App):
    def build(self):
        self.label = Label(text="Initializing GPS...")
        return self.label

    def on_start(self):
        if platform == 'android':
            from android.permissions import request_permissions, Permission
            request_permissions([Permission.ACCESS_FINE_LOCATION, Permission.ACCESS_COARSE_LOCATION])
        
        try:
            gps.configure(on_location=self.on_location, on_status=self.on_status)
            gps.start(minTime=1000, minDistance=1)
        except NotImplementedError:
            self.label.text = "GPS not available on this platform"

    @mainthread
    def on_location(self, **kwargs):
        lat = kwargs.get('lat', 'Unknown')
        lon = kwargs.get('lon', 'Unknown')
        self.label.text = f"Lat: {lat}\nLon: {lon}"

    @mainthread
    def on_status(self, stype, status):
        pass

    def on_pause(self):
        gps.stop()
        return True

    def on_resume(self):
        gps.start(minTime=1000, minDistance=1)

if __name__ == '__main__':
    GpsApp().run()