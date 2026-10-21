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
    def show_coming_soon(self, feature):
        popup = Popup(
            title="Coming Soon",
            content=Label(
                text=f"{feature} is currently under development."
            ),
            size_hint=(0.7, 0.4)
        )
        popup.open()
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