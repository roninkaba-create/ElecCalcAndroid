"""Responsive application layout."""

from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.scrollview import ScrollView
from kivy.uix.screenmanager import ScreenManager, SlideTransition

from ui.screens.project_list import ProjectListScreen
from ui.screens.lighting_screen import LightingScreen
from ui.screens.tgbt_screen import TgbtScreen
from ui.screens.cables_screen import CablesScreen
from ui.screens.balance_screen import BalanceScreen
from ui.screens.summary_screen import SummaryScreen


def build_app_layout(project):
    root = BoxLayout(orientation="vertical")
    header = Label(
        text="ElecCalc - Dimensionnement electrique",
        bold=True, size_hint_y=None, height=48,
    )
    root.add_widget(header)
    navigation_scroll = ScrollView(
        size_hint_y=None, height=48, do_scroll_y=False,
        bar_width=0,
    )
    navigation = BoxLayout(
        orientation="horizontal", size_hint_x=None, spacing=4,
    )
    navigation.bind(minimum_width=navigation.setter("width"))
    navigation_scroll.add_widget(navigation)
    manager = ScreenManager(transition=SlideTransition())
    root.add_widget(navigation_scroll)
    root.add_widget(manager)
    screens = (
        ("project", "Projet", ProjectListScreen(project=project)),
        ("lighting", "Eclairage", LightingScreen(project=project)),
        ("tgbt", "TGBT", TgbtScreen(project=project)),
        ("cables", "Cables", CablesScreen(project=project)),
        ("balance", "Bilan", BalanceScreen(project=project)),
        ("summary", "Synthese", SummaryScreen(project=project)),
    )
    for name, label, screen in screens:
        screen.name = name
        manager.add_widget(screen)
        button = Button(text=label, size_hint_x=None, width=112)
        button.bind(on_release=lambda _button, target=name: setattr(manager, "current", target))
        navigation.add_widget(button)
    manager.current = "project"
    return root
