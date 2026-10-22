from kivy.app import App
from kivy.uix.gridlayout import GridLayout
from kivy.uix.popup import Popup
from kivy.uix.label import Label
from pymongo import MongoClient
from geocoder_engine import GeocoderEngine
import time
from pymongo import MongoClient
from mongo_db import WalkRecord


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


class ExitPopup(Popup):
    pass

class WalkRecord:
    "Creating walk record class"
    def __init__(self):
        self.start_time = time.time()
        self.end_time = None
        self.route_coordinates = [] 
        "Connecting to MongoDB"
        self.client = MongoClient("mongodb://localhost:27017/")
        self.db = self.client["trashtrack_db"]
        self.collection = self.db["walk_records"]

    "Recording the walk route coordinates"
    def add_point(self, lat, long):
        self.route_coordinates.append((lat, long))

    "Stopping the walk to save the record to MongoDB"
    def stop_walk(self):
        self.end_time = time.time()
        self.save_to_mongo()

    "Calculating the duration of the walk in seconds"
    def get_duration(self):
        if self.end_time:
            return int(self.end_time - self.start_time)
        return int(time.time() - self.start_time)

    "Converting the walk record to a dictionary for MongoDB storage"
    def to_dict(self):
        return {
            "start_time": self.start_time,
            "end_time": self.end_time,
            "duration_seconds": self.get_duration(),
            "route_coordinates": self.route_coordinates
        }

    "Saving the walk record to MongoDB"
    def save_to_mongo(self):
        document = self.to_dict()
        result = self.collection.insert_one(document)
        print(f"Saved walk record with MongoDB ID: {result.inserted_id}")


class TrashTrackApp(App):
    def build(self):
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
