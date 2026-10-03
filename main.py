from kivy.app import App
from kivy.uix.label import Label
from kivy.uix.widget import Widget


class MyGrid(Widget):
    ...


# Main App Class
class TrashTrackApp(App):
    def build(self):
        return MyGrid()


# Main function
if __name__ == "__main__":
    TrashTrackApp().run()
