from kivymd.uix.card import MDCard
from kivymd.uix.label import MDLabel


class ResultCard(MDCard):
    def __init__(self, title: str, ok: bool, **kwargs):
        super().__init__(**kwargs)
        self.size_hint_y = None
        self.height = "96dp"
        badge = "[OK]" if ok else "[ALERTE]"
        color = (0.1, 0.6, 0.2, 1) if ok else (0.8, 0.1, 0.1, 1)
        label = MDLabel(text=f"{title}\n{badge}", theme_text_color="Custom", text_color=color)
        self.add_widget(label)
