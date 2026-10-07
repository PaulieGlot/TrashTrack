from kivy.app import App
from kivy.uix.gridlayout import GridLayout
from kivy.uix.popup import Popup
from kivymd.uix.button import MDIconButton
from kivymd.app import MDApp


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
