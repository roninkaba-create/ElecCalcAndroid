from kivy.core.text import Label as CoreLabel
from kivy.graphics import Color, Line, Rectangle
from kivy.uix.widget import Widget


class SingleLineCanvas(Widget):
    def __init__(self, labels=None, **kwargs):
        super().__init__(**kwargs)
        self.labels = labels or ["HTA/BT", "Disjoncteur general", "TGBT", "Departs"]
        self.bind(size=self.draw, pos=self.draw)

    def draw(self, *args):
        self.canvas.clear()
        if not self.labels:
            return
        margin = 12
        gap = 8
        node_width = min(96, (self.width - 2 * margin - gap * (len(self.labels) - 1)) / len(self.labels))
        node_width = max(48, node_width)
        node_height = min(42, max(32, self.height - 12))
        total_width = node_width * len(self.labels) + gap * (len(self.labels) - 1)
        start_x = self.x + max(margin, (self.width - total_width) / 2)
        y = self.y + self.height / 2
        with self.canvas:
            Color(0.2, 0.5, 0.8, 1)
            for index, text in enumerate(self.labels):
                x = start_x + index * (node_width + gap)
                if index:
                    Line(
                        points=[x - gap, y, x, y],
                        width=1.5,
                    )
                Rectangle(pos=(x, y - node_height / 2), size=(node_width, node_height))
                label = CoreLabel(text=text, font_size=11, color=(1, 1, 1, 1))
                label.refresh()
                texture = label.texture
                label_x = x + (node_width - texture.width) / 2
                label_y = y - texture.height / 2
                Color(1, 1, 1, 1)
                Rectangle(texture=texture, pos=(label_x, label_y), size=texture.size)
                Color(0.2, 0.5, 0.8, 1)
