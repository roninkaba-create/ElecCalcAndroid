"""ElecCalc KivyMD entry point."""

from kivymd.app import MDApp

from ui.app_layout import build_app_layout
from data.storage import mechanical_factory_example


class ElecCalcApp(MDApp):
    def build(self):
        self.theme_cls.primary_palette = "Blue"
        self.title = "ElecCalc"
        return build_app_layout(mechanical_factory_example())


if __name__ == "__main__":
    ElecCalcApp().run()
