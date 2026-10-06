from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.popup import Popup
from plyer import gps


class AppGrid(BoxLayout):
    def btn_exit(self):
        popup = ExitPopup()
        popup.open(self)


class ExitPopup(Popup):
    pass


class TrashTrackApp(App):
    def build(self):
        return AppGrid()


if __name__ == "__main__":
    TrashTrackApp().run()
