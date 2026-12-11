"""Reusable mobile-friendly form layout for calculation screens."""

from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.scrollview import ScrollView
from kivy.uix.textinput import TextInput
from kivy.uix.boxlayout import BoxLayout
from kivymd.uix.screen import MDScreen


class FormScreen(MDScreen):
    def __init__(self, title, fields, action, action_label="Calculer", **kwargs):
        super().__init__(**kwargs)
        self.form_inputs = {}
        self.action = action
        layout = BoxLayout(orientation="vertical", padding=12, spacing=8)
        self.main_layout = layout
        self.title_label = Label(
            text=title, bold=True, font_size="20sp",
            size_hint_y=None, height=44,
        )
        layout.add_widget(self.title_label)
        scroll = ScrollView(do_scroll_x=False)
        fields_layout = BoxLayout(
            orientation="vertical", spacing=8, padding=(2, 4),
            size_hint_y=None,
        )
        fields_layout.bind(minimum_height=fields_layout.setter("height"))
        for key, label, default in fields:
            row = BoxLayout(
                orientation="vertical", spacing=2,
                size_hint_y=None, height=72,
            )
            row.add_widget(Label(
                text=label, halign="left", valign="middle",
                size_hint_y=None, height=24,
            ))
            input_widget = TextInput(
                text=str(default), multiline=False,
                size_hint_y=None, height=44,
                input_filter="int" if isinstance(default, int) else None,
            )
            self.form_inputs[key] = input_widget
            row.add_widget(input_widget)
            fields_layout.add_widget(row)
        scroll.add_widget(fields_layout)
        layout.add_widget(scroll)
        self.result_label = Label(
            text="Saisissez les parametres puis lancez le calcul.",
            size_hint_y=None, height=84, halign="left", valign="middle",
        )
        self.result_label.bind(size=self._fit_result_text, texture_size=self._fit_result_height)
        layout.add_widget(self.result_label)
        self.action_button = Button(
            text=action_label, size_hint_y=None, height=48,
        )
        self.action_button.bind(on_release=self._run_action)
        layout.add_widget(self.action_button)
        self.add_widget(layout)

    def _fit_result_text(self, _widget, size):
        self.result_label.text_size = (size[0] - 16, None)

    def _fit_result_height(self, _widget, texture_size):
        self.result_label.height = max(68, texture_size[1] + 16)

    def value(self, key):
        return self.form_inputs[key].text.strip()

    def number(self, key):
        try:
            value = float(self.value(key).replace(",", "."))
        except ValueError as error:
            raise ValueError(f"Valeur numerique invalide: {key}") from error
        return value

    def integer(self, key):
        try:
            return int(self.value(key))
        except ValueError as error:
            raise ValueError(f"Valeur entiere invalide: {key}") from error

    def show_result(self, text, compliant=None):
        self.result_label.text = text
        self.result_label.color = (
            (0.12, 0.48, 0.23, 1) if compliant else (0.72, 0.12, 0.12, 1)
        ) if compliant is not None else (0.1, 0.1, 0.1, 1)

    def _run_action(self, *_args):
        try:
            self.action()
        except ValueError as error:
            self.show_result(f"Erreur de saisie: {error}", compliant=False)
