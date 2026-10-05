# Here are the Imports
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout


# Grid Class
class MyGrid(BoxLayout):
    ...


# Main App Class
class TrashTrackApp(App):
    def build(self):
        return MyGrid()


# Main function
if __name__ == "__main__":
    TrashTrackApp().run()
