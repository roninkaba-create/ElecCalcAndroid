from kivy.metrics import dp
from kivy.uix.scrollview import ScrollView
from kivy.uix.screenmanager import ScreenManager

from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.button import MDButton, MDButtonText
from kivymd.uix.card import MDCard
from kivymd.uix.label import MDLabel
from kivymd.uix.screen import MDScreen
from kivymd.uix.textfield import MDTextField, MDTextFieldHintText

from core.models import Cable, Depart, Project, Receiver
from data.storage import load_project, save_project
from ui.theme import ACCENT, CARD, CARD_LIST, SUCCESS, TEXT, TEXT_SECONDARY, WARNING


class ProjectScreen(MDScreen):
    def __init__(self, project=None, **kwargs):
        super().__init__(**kwargs)
        self.project = project or Project("Nouveau projet")
        self.fields = {}
        self.criticality = "Normal"
        self.nonlinear = False

        root = MDBoxLayout(orientation="vertical", md_bg_color=CARD, padding=0)
        title = MDLabel(
            text="Projet & récepteurs",
            bold=True,
            font_style="Headline",
            size_hint_y=None,
            height=dp(64),
            padding=(dp(16), dp(12)),
            theme_text_color="Custom",
            text_color=TEXT,
        )
        root.add_widget(title)

        scroll = ScrollView(do_scroll_x=False)
        content = MDBoxLayout(
            orientation="vertical",
            spacing=dp(12),
            padding=(dp(12), dp(8)),
            size_hint_y=None,
        )
        content.bind(minimum_height=content.setter("height"))

        content.add_widget(self._project_card())
        content.add_widget(self._receiver_card())
        content.add_widget(self._protection_card())

        self.status = MDLabel(
            text="",
            size_hint_y=None,
            height=dp(44),
            halign="left",
            valign="middle",
            theme_text_color="Custom",
            text_color=TEXT_SECONDARY,
        )
        content.add_widget(self.status)

        action = MDButton(
            MDButtonText(text="AJOUTER LE RÉCEPTEUR"),
            style="filled",
            md_bg_color=ACCENT,
            size_hint_y=None,
            height=dp(52),
        )
        action.bind(on_release=lambda *_args: self.add_receiver())
        content.add_widget(action)

        secondary = MDBoxLayout(
            orientation="horizontal",
            spacing=dp(8),
            size_hint_y=None,
            height=dp(44),
        )
        for caption, callback in (
            ("Sauvegarder", self.save),
            ("Charger", self.load),
            ("Supprimer", self.remove_last_receiver),
        ):
            button = MDButton(
                MDButtonText(text=caption),
                style="text",
                size_hint_x=1,
                size_hint_y=None,
                height=dp(44),
            )
            button.bind(on_release=lambda _button, action=callback: action())
            secondary.add_widget(button)
        content.add_widget(secondary)

        self.receiver_list = MDBoxLayout(
            orientation="vertical",
            spacing=dp(8),
            padding=(0, dp(8)),
            size_hint_y=None,
        )
        self.receiver_list.bind(minimum_height=self.receiver_list.setter("height"))
        content.add_widget(self.receiver_list)

        scroll.add_widget(content)
        root.add_widget(scroll)
        self.add_widget(root)
        self._refresh_receivers()

    def _card(self, title):
        card = MDCard(
            orientation="vertical",
            md_bg_color=CARD,
            radius=[16],
            padding=dp(16),
            spacing=dp(12),
            size_hint_y=None,
        )
        card.bind(minimum_height=card.setter("height"))
        card.add_widget(MDLabel(
            text=title,
            bold=True,
            size_hint_y=None,
            height=dp(28),
            theme_text_color="Custom",
            text_color=ACCENT,
        ))
        return card

    def _field(self, key, hint, default="", numeric=False):
        field = MDTextField(
            MDTextFieldHintText(text=hint),
            mode="filled",
            text=str(default),
            size_hint_y=None,
            height=dp(56),
        )
        if numeric:
            field.input_filter = "float"
        self.fields[key] = field
        return field

    def _row(self, *widgets):
        row = MDBoxLayout(
            orientation="horizontal",
            spacing=dp(8),
            size_hint_y=None,
            height=max(dp(56), max((getattr(widget, "height", dp(56)) for widget in widgets), default=dp(56))),
        )
        for widget in widgets:
            widget.size_hint_x = 1
            row.add_widget(widget)
        return row

    def _project_card(self):
        card = self._card("Projet")
        card.add_widget(self._field("project_name", "Nom du projet", self.project.name))
        card.add_widget(self._field("filename", "Fichier JSON", "usine_mecanique.json"))
        card.add_widget(self._row(
            self._field("voltage", "Tension U (V)", self.project.system_voltage_v, True),
            self._field("phase_voltage", "Tension V (V)", self.project.phase_voltage_v, True),
            self._field("frequency", "Fréquence (Hz)", self.project.frequency_hz, True),
        ))
        return card

    def _receiver_card(self):
        card = self._card("Nouveau récepteur")
        card.add_widget(self._field("receiver_name", "Nom du récepteur", "Moteur"))
        card.add_widget(self._row(
            self._field("quantity", "Quantité", 1, True),
            self._field("power", "Puissance (kW)", 1.0, True),
        ))
        card.add_widget(self._row(
            self._field("power_factor", "cos φ", 0.9, True),
            self._field("efficiency", "η", 0.9, True),
        ))
        card.add_widget(self._row(
            self._field("utilization", "Ku", 1.0, True),
            self._field("simultaneity", "Ks", 1.0, True),
            self._field("reserve", "Réserve", 1.0, True),
        ))

        choices = MDBoxLayout(
            orientation="horizontal",
            spacing=dp(6),
            size_hint_y=None,
            height=dp(44),
        )
        for value in ("Normal", "Essentielle", "Sensible"):
            button = MDButton(
                MDButtonText(text=value),
                style="text",
                size_hint_x=1,
            )
            button.bind(on_release=lambda _button, choice=value: self._set_criticality(choice))
            choices.add_widget(button)
        card.add_widget(choices)

        nonlinear = MDButton(
            MDButtonText(text="Charge non linéaire"),
            style="text",
            size_hint_y=None,
            height=dp(44),
        )
        nonlinear._eleccalc_text = nonlinear.children[0]
        nonlinear.bind(on_release=lambda *_args: self._toggle_nonlinear(nonlinear))
        card.add_widget(nonlinear)
        self.nonlinear_button = nonlinear
        return card

    def _protection_card(self):
        card = self._card("Protection & départ")
        card.add_widget(self._field("breaker_reference", "Référence disjoncteur", "A9N18375"))
        card.add_widget(self._row(
            self._field("breaker_rating", "Calibre (A)", 32.0, True),
            self._field("breaker_curve", "Courbe", "C"),
        ))
        card.add_widget(self._row(
            self._field("cable_phases", "Phases", 3, True),
            self._field("cable_length", "Longueur (m)", 30.0, True),
        ))
        # Hidden/default values preserve existing project/depart behavior.
        self.fields["cable_section"] = "6"
        self.fields["cable_material"] = "Cu"
        self.fields["protection_type"] = "disjoncteur"
        self.fields["installation_mode"] = "C"
        return card

    def _set_criticality(self, value):
        self.criticality = value

    def _toggle_nonlinear(self, button):
        self.nonlinear = not self.nonlinear
        button._eleccalc_text.text = "Charge non linéaire: oui" if self.nonlinear else "Charge non linéaire: non"

    def value(self, key):
        field = self.fields[key]
        return field.text.strip() if isinstance(field, MDTextField) else str(field)

    def number(self, key):
        try:
            return float(self.value(key).replace(",", "."))
        except ValueError as error:
            raise ValueError(f"Valeur numérique invalide: {key}") from error

    def integer(self, key):
        try:
            return int(float(self.value(key)))
        except ValueError as error:
            raise ValueError(f"Valeur entière invalide: {key}") from error

    def _apply_project_fields(self):
        name = self.value("project_name")
        if not name:
            raise ValueError("Le nom du projet est obligatoire")
        voltage = self.number("voltage")
        phase_voltage = self.number("phase_voltage")
        frequency = self.number("frequency")
        if min(voltage, phase_voltage, frequency) <= 0:
            raise ValueError("Tensions et fréquence doivent être positives")
        self.project.name = name
        self.project.system_voltage_v = voltage
        self.project.phase_voltage_v = phase_voltage
        self.project.frequency_hz = frequency

    def add_receiver(self):
        try:
            self._apply_project_fields()
            quantity = self.integer("quantity")
            power = self.number("power")
            pf = self.number("power_factor")
            efficiency = self.number("efficiency")
            ku = self.number("utilization")
            ks = self.number("simultaneity")
            reserve = self.number("reserve")
            phases = self.integer("cable_phases")
            cable_length = self.number("cable_length")
            cable_section = self.number("cable_section")
            breaker_rating = self.number("breaker_rating")
            if quantity <= 0 or power < 0:
                raise ValueError("Quantité positive et puissance non négative requises")
            if not 0 < pf <= 1 or not 0 < efficiency <= 1:
                raise ValueError("cos φ et rendement doivent être dans ]0, 1]")
            if phases not in (1, 3) or min(cable_length, cable_section, breaker_rating) <= 0:
                raise ValueError("Phases, longueur, section et calibre invalides")
            name = self.value("receiver_name")
            if not name:
                raise ValueError("Le nom du récepteur est obligatoire")

            receiver = Receiver(
                name=name,
                quantity=quantity,
                power_kw=power,
                power_factor=pf,
                efficiency=efficiency,
                utilization_factor=ku,
                simultaneity_factor=ks,
                reserve_factor=reserve,
                criticality=self.criticality,
                nonlinear=self.nonlinear,
            )
            cable = Cable(
                name=name,
                phases=phases,
                length_m=cable_length,
                section_mm2=cable_section,
                material=self.fields["cable_material"],
                installation_mode=self.fields["installation_mode"],
            )
            self.project.receivers.append(receiver)
            self.project.departs.append(Depart(
                name=name,
                receiver=receiver,
                cable=cable,
                breaker_rating_a=breaker_rating,
                breaker_curve=self.value("breaker_curve").upper(),
                protection_type=self.fields["protection_type"],
                breaker_reference=self.value("breaker_reference"),
            ))
            self._refresh_receivers()
            self.status.text = f"Récepteur ajouté — {name}"
            self.status.text_color = SUCCESS
        except (ValueError, OSError) as error:
            self.status.text = f"Erreur : {error}"
            self.status.text_color = WARNING

    def remove_last_receiver(self):
        if not self.project.receivers:
            self.status.text = "Aucun récepteur à supprimer."
            return
        removed = self.project.receivers.pop()
        for index in range(len(self.project.departs) - 1, -1, -1):
            if self.project.departs[index].receiver.name == removed.name:
                self.project.departs.pop(index)
                break
        self._refresh_receivers()
        self.status.text = f"Récepteur supprimé — {removed.name}"

    def save(self):
        try:
            self._apply_project_fields()
            path = save_project(self.project, self.value("filename"))
            self.status.text = f"Projet sauvegardé — {path.name}"
            self.status.text_color = SUCCESS
        except (OSError, ValueError) as error:
            self.status.text = f"Échec de sauvegarde : {error}"
            self.status.text_color = WARNING

    def load(self):
        try:
            loaded = load_project(self.value("filename"))
        except (OSError, ValueError) as error:
            self.status.text = f"Échec de chargement : {error}"
            self.status.text_color = WARNING
            return
        self.project.name = loaded.name
        self.project.system_voltage_v = loaded.system_voltage_v
        self.project.phase_voltage_v = loaded.phase_voltage_v
        self.project.frequency_hz = loaded.frequency_hz
        self.project.locals = loaded.locals
        self.project.receivers = loaded.receivers
        self.project.departs = loaded.departs
        for key, value in (
            ("project_name", loaded.name),
            ("voltage", loaded.system_voltage_v),
            ("phase_voltage", loaded.phase_voltage_v),
            ("frequency", loaded.frequency_hz),
        ):
            self.fields[key].text = str(value)
        self._refresh_receivers()
        self.status.text = f"Projet chargé — {loaded.name}"
        self.status.text_color = SUCCESS

    def _refresh_receivers(self):
        self.receiver_list.clear_widgets()
        for receiver in reversed(self.project.receivers[-20:]):
            card = MDCard(
                orientation="horizontal",
                padding=dp(12),
                md_bg_color=CARD_LIST,
                radius=[12],
                size_hint_y=None,
                height=dp(64),
            )
            card.add_widget(MDLabel(
                text=receiver.name,
                bold=True,
                theme_text_color="Custom",
                text_color=TEXT,
            ))
            card.add_widget(MDLabel(
                text=f"{receiver.quantity}×  {receiver.power_kw:g} kW\ncos φ {receiver.power_factor:g}",
                halign="right",
                theme_text_color="Custom",
                text_color=TEXT_SECONDARY,
            ))
            self.receiver_list.add_widget(card)
