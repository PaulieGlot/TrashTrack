from kivy.app import App
from kivy.uix.gridlayout import GridLayout
from kivy.uix.popup import Popup


class AppGrid(GridLayout):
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
