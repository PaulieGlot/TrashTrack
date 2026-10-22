from kivy.app import App
from kivy.uix.gridlayout import GridLayout
from kivy.uix.popup import Popup
from kivy.uix.screenmanager import Screen, ScreenManager
from kivy.lang import Builder
from kivy.uix.label import Label
from pymongo import MongoClient
from geocoder_engine import GeocoderEngine

Builder.load_file("high_level_rpt.kv")

class AppGrid(GridLayout):
    def btn_start(self):
        engine = GeocoderEngine()
        lat_long = engine.get_user_lat_long()

        if lat_long is None:
            self.ids.main_label.text = "Location unavailable"
        else:
            lat, long = lat_long
            self.ids.main_label.text = (
                f"Latitude: {lat:.6f}\n"
                f"Longitude: {long:.6f}"
            )




    def btn_exit(self):
        popup = ExitPopup()
        popup.open(self)

    def btn_highlevelrpt(self):
        on_release: app.sm.current = "highlevelrpt"

class ExitPopup(Popup):
    pass

class HighLevelReportScreen(Screen):
    pass



class TrashTrackApp(App):
    def build(self):
        self.sm = ScreenManager()

        # Main screen
        main_screen = Screen(name="main")
        main_screen.add_widget(AppGrid())
        self.sm.add_widget(main_screen)

        # High Level Reports screen
        report_screen = HighLevelReportScreen(name="high_level_rpt")
        self.sm.add_widget(report_screen)

        return self.sm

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
