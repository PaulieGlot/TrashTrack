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


class TrashTrackApp(MDApp):
    def build(self):
        return AppGrid()


if __name__ == "__main__":
    TrashTrackApp().run()