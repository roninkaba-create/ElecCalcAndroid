"""ElecCalc KivyMD entry point."""

from kivymd.app import MDApp
from kivy.core.window import Window

from ui.app_layout import build_app_layout
from ui.theme import apply_dark_theme, BACKGROUND
from data.storage import mechanical_factory_example


class ElecCalcApp(MDApp):
    def build(self):
        apply_dark_theme(self)
        self.title = "ElecCalc"
        Window.clearcolor = (11 / 255, 15 / 255, 25 / 255, 1)
        return build_app_layout(mechanical_factory_example())


if __name__ == "__main__":
    ElecCalcApp().run()
