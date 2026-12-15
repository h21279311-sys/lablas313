import threading
from kivy.clock import Clock
from kivy.graphics import Color, Rectangle
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.scrollview import ScrollView
from kivy.uix.textinput import TextInput

from tools.port_scanner import run_target_scan


class TerminalScreen(BoxLayout):
    def __init__(self, on_back, **kwargs):
        super().__init__(orientation="vertical", padding=12, spacing=10, **kwargs)
        self.on_back = on_back
        self._stop_event = threading.Event()
        self._current_tool = None

        with self.canvas.before:
            Color(0, 0, 0, 1)
            self._bg_rect = Rectangle(pos=self.pos, size=self.size)
        self.bind(pos=self._update_bg, size=self._update_bg)

        # شريط علوي: زر رجوع + عنوان الطرفية
        top_bar = BoxLayout(orientation="horizontal", size_hint_y=None, height=48, spacing=8)
        back_btn = Button(
            text="Back",
            size_hint_x=None,
            width=90,
            background_normal="",
            background_color=(0.2, 0.2, 0.2, 1),
            color=(1, 1, 1, 1),
        )
        back_btn.bind(on_press=self._handle_back)
        top_bar.add_widget(back_btn)

        self.header_label = Label(
            text="Lablas313@termux:~$ ",
            font_size="15sp",
            bold=True,
            color=(0.1, 1.0, 0.45, 1),
            halign="left",
            valign="middle",
        )
        self.header_label.bind(size=self.header_label.setter("text_size"))
        top_bar.add_widget(self.header_label)
        self.add_widget(top_bar)

        # منطقة إدخال الهدف (اسم موقع أو رابط)
        input_row = BoxLayout(orientation="horizontal", size_hint_y=None, height=50, spacing=8)
        self.target_input = TextInput(
            hint_text="Enter the url : ",
            multiline=False,
            background_color=(0.1, 0.1, 0.1, 1),
            foreground_color=(0.9, 1.0, 0.9, 1),
            cursor_color=(0.1, 1.0, 0.45, 1),
        )
        input_row.add_widget(self.target_input)

        self.run_btn = Button(
            text="Start_Scan",
            size_hint_x=None,
            width=85,
            background_normal="",
            background_color=(0.05, 0.55, 0.25, 1),
            color=(1, 1, 1, 1),
        )
        self.run_btn.bind(on_press=self._start_scan)
        input_row.add_widget(self.run_btn)

        self.stop_btn = Button(
            text="Stop",
            size_hint_x=None,
            width=80,
            background_normal="",
            background_color=(0.55, 0.12, 0.12, 1),
            color=(1, 1, 1, 1),
        )
        self.stop_btn.bind(on_press=self._stop_scan)
        input_row.add_widget(self.stop_btn)

        self.input_row = input_row
        self.add_widget(input_row)

        # شاشة عرض المخرجات القابلة للتمرير
        self.scroll = ScrollView(do_scroll_x=False, do_scroll_y=True)
        self.output_label = Label(
            text="",
            font_size="14sp",
            color=(0.85, 0.95, 0.85, 1),
            size_hint_y=None,
            halign="left",
            valign="top",
            padding=[6, 6],
        )
        self.output_label.bind(
            width=lambda instance, w: setattr(instance, "text_size", (w, None)),
            texture_size=lambda instance, s: setattr(instance, "height", max(s[1] + 20, self.scroll.height)),
        )
        self.scroll.add_widget(self.output_label)
        self.add_widget(self.scroll)

    def load_tool(self, tool_key: str, tool_title: str = ""):
        self._stop_event.clear()
        self._current_tool = tool_key
        self.header_label.text = f"Lablas313 [{tool_key}]"
        self.output_label.text = ""
        self.target_input.text = ""
        self.input_row.disabled = False
        self.append_line(f"Lablas313 Terminal Ready - {tool_key}")
        self.append_line("----------------------------------------")
        self.append_line("Enter the url : ")

    def load_maintenance(self, button_label: str = ""):
        self._stop_event.clear()
        self._current_tool = None
        title = button_label if button_label else "Maintenance"
        self.header_label.text = f"Lablas313 [{title}]"
        self.output_label.text = ""
        self.input_row.disabled = True
        self.append_line("[!] Currently under maintenance.")
        self.append_line("[i] This tool is not enabled in the current version.")
        
    
    def append_line(self, line: str):
        def _update(dt):
            current = self.output_label.text
            self.output_label.text = f"{current}\n{line}" if current else line
            Clock.schedule_once(lambda _dt: setattr(self.scroll, "scroll_y", 0), 0.05)

        Clock.schedule_once(_update, 0)

    def _start_scan(self, instance):
        if self._current_tool != "port_scanner":
            return
        raw_target = self.target_input.text
        self._stop_event.clear()
        self.run_btn.disabled = True
        self.append_line("----------------------------------------")

        def _worker():
            try:
                run_target_scan(raw_target, self.append_line, self._stop_event)
            finally:
                Clock.schedule_once(lambda dt: setattr(self.run_btn, "disabled", False), 0)

        threading.Thread(target=_worker, daemon=True).start()

    def _stop_scan(self, instance):
        self._stop_event.set()

    def _handle_back(self, instance):
        self._stop_event.set()
        self.on_back()

    def _update_bg(self, instance, value):
        self._bg_rect.pos = instance.pos
        self._bg_rect.size = instance.size