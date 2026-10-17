from kivy.app import App
from kivy.uix.gridlayout import GridLayout
from kivy.uix.popup import Popup
from kivy.uix.label import Label
from kivy.utils import platform
from kivy.clock import mainthread
from plyer import gps
import sqlite3


class AppGrid(GridLayout):
    def btn_start(self):
        print("Start Tracking!")
    def btn_exit(self):
        popup = ExitPopup()
        popup.open(self)


class ExitPopup(Popup):
    pass


class TrashTrackApp(App):
    def build(self):
        self.label = Label(text="GPS Waiting for location permissions")
        self.layout = AppGrid()
        return self.layout
    def on_start(self):
        if platform == "android":
            from android.permissions import (
                request_permissions,
                Permission
            )

            request_permissions([
                Permission.ACCESS_FINE_LOCATION,
                Permission.ACCESS_COARSE_LOCATION
            ])
        else:
            self.label.text = (
                "GPS testing is best done on Android"
            )
    def start_gps(self):
        try:
            gps.configure(
                on_location=self.on_location,
                on_status=self.on_status
            )
            gps.start(
                minTime=1000,
                minDistance=1
            )
        except (NotImplementedError, Exception) as e:
            print("GPS error:", e)

    @mainthread
    def on_location(self, **kwargs):
        lat = kwargs.get("lat", "Unknown")
        lon = kwargs.get("lon", "Unknown")

        print(f"Latitude: {lat}, Longitude: {lon}")
        self.label.text = f"Lat: {lat}\nLon: {lon}"

    @mainthread
    def on_status(self, stype, status):
        print("GPS status:", stype, status)

    def on_pause(self):
        try:
            gps.stop()
        except Exception:
            pass
        return True

    def on_resume(self):
        return True

    def on_stop(self):
        try:
            gps.stop()
        except Exception:
            pass

connection = sqlite3.connect("trashtrack.db")
cursor = connection.cursor()
cursor.execute('''CREATE TABLE IF NOT EXISTS trash_records (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    trash_type TEXT NOT NULL,
    quantity INTEGER NOT NULL,
    location TEXT
    )''')

cursor.execute('''
INSERT INTO trash_records (trash_type, quantity, location)
VALUES (?, ?, ?)
''', ("Plastic", 5, "Park" ))

connection.commit()
cursor.execute('SELECT * FROM trash_records')
records = cursor.fetchall()

connection.close()

if __name__ == "__main__":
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
# if __name__ == '__main__':
#    GpsApp().run()
