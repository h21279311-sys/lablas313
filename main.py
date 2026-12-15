# -*- coding: utf-8 -*-
from kivy.app import App
from kivy.core.window import Window
from kivy.uix.screenmanager import NoTransition, Screen, ScreenManager
from kivy.utils import platform


from ui.home_screen import HomeScreen
from ui.terminal_screen import TerminalScreen

if platform not in ("android", "ios"):
    Window.size = (390, 844)

Window.set_icon("assets/image2.png")

class Lablas313App(App):
    def build(self):
        self.title = ("Lablas-[RAT]")
        sm = ScreenManager(transition=NoTransition())

        home_screen_widget = HomeScreen(
            on_open_tool=self.open_tool_screen,
            on_maintenance=self.open_maintenance_screen,
        )
        self.terminal_screen_widget = TerminalScreen(on_back=self.go_home)

        home_view = Screen(name="home")
        home_view.add_widget(home_screen_widget)

        terminal_view = Screen(name="terminal")
        terminal_view.add_widget(self.terminal_screen_widget)

        sm.add_widget(home_view)
        sm.add_widget(terminal_view)
        self.sm = sm
        return sm

    def open_tool_screen(self, tool_key: str, tool_title: str):
        self.terminal_screen_widget.load_tool(tool_key, tool_title)
        self.sm.current = "terminal"

    def open_maintenance_screen(self, button_label: str):
        self.terminal_screen_widget.load_maintenance(button_label)
        self.sm.current = "terminal"

    def go_home(self):
        self.sm.current = "home"


if __name__ == "__main__":
    Lablas313App().run()