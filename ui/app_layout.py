"""Responsive application layout."""

from kivy.metrics import dp
from kivy.uix.screenmanager import ScreenManager, SlideTransition

from kivymd.uix.boxlayout import MDBoxLayout
from kivymd.uix.button import MDButton, MDButtonText

from ui.screens.project_screen import ProjectScreen
from ui.screens.lighting_screen import LightingScreen
from ui.screens.tgbt_screen import TgbtScreen
from ui.screens.cables_screen import CablesScreen
from ui.screens.balance_screen import BalanceScreen
from ui.theme import ACCENT, BACKGROUND, CARD, TEXT


def build_app_layout(project):
    root = MDBoxLayout(
        orientation="vertical",
        md_bg_color=BACKGROUND,
    )
    manager = ScreenManager(transition=SlideTransition())
    root.add_widget(manager)
    screens = (
        ("project", "Projet", ProjectScreen(project=project)),
        ("lighting", "Eclairage", LightingScreen(project=project)),
        ("tgbt", "TGBT", TgbtScreen(project=project)),
        ("cables", "Cables", CablesScreen(project=project)),
        ("balance", "Bilan", BalanceScreen(project=project)),
    )
    for name, _label, screen in screens:
        screen.name = name
        manager.add_widget(screen)

    bottom = MDBoxLayout(
        orientation="horizontal",
        size_hint_y=None,
        height=dp(64),
        md_bg_color=CARD,
        padding=(dp(4), dp(4)),
    )
    for name, label, _screen in screens:
        button = MDButton(
            MDButtonText(text=label),
            style="text",
            size_hint_x=1,
            size_hint_y=None,
            height=dp(56),
        )
        button.bind(
            on_release=lambda _button, target=name: setattr(manager, "current", target)
        )
        bottom.add_widget(button)

    root.add_widget(bottom)
    manager.current = "project"
    return root
