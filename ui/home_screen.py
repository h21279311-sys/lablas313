import os
from kivy.graphics import Color, Rectangle
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.image import Image
from kivy.uix.label import Label
from kivy.uix.scrollview import ScrollView

# غيّر هذا المسار إلى مسار الصورة التي تريد إظهارها على شاشة الموبايل
BANNER_IMAGE_PATH = "assets/image.png"


class HomeScreen(BoxLayout):
    def __init__(self, on_open_tool, on_maintenance, **kwargs):
        super().__init__(orientation="vertical", padding=16, spacing=12, **kwargs)
        self.on_open_tool = on_open_tool
        self.on_maintenance = on_maintenance

        with self.canvas.before:
            Color(0, 0, 0, 1)
            self._bg_rect = Rectangle(pos=self.pos, size=self.size)
        self.bind(pos=self._update_bg, size=self._update_bg)

        # عنوان التطبيق بالأعلى
        title_label = Label(
            text="Lablas-[RAT]",
            font_size="28sp",
            bold=True,
            color=(0.1, 1.0, 0.45, 1),
            size_hint_y=None,
            height=54,
        )
        self.add_widget(title_label)

        # مكان عرض الصورة في شاشة الموبايل
        if BANNER_IMAGE_PATH and os.path.exists(BANNER_IMAGE_PATH):
            banner = Image(
                source=BANNER_IMAGE_PATH,
                size_hint_y=None,
                height=160,
                allow_stretch=True,
                keep_ratio=True,
            )
            self.add_widget(banner)
        else:
            img_placeholder = Label(
                text=f"[مسار الصورة: {BANNER_IMAGE_PATH} — ضع صورتك هنا]",
                font_size="12sp",
                color=(0.55, 0.55, 0.55, 1),
                size_hint_y=None,
                height=36,
            )
            self.add_widget(img_placeholder)

        # قائمة تمرير باللمس للأزرار (تستوعب عدداً كبيراً من الأزرار مستقبلاً)
        scroll = ScrollView(do_scroll_x=False, do_scroll_y=True)
        buttons_box = BoxLayout(
            orientation="vertical",
            spacing=12,
            size_hint_y=None,
            padding=[0, 4, 0, 20],
        )
        buttons_box.bind(minimum_height=buttons_box.setter("height"))

        # الزر الأول الفعال: أداة فحص
        scan_btn = Button(
            text="url_scan",
            font_size="18sp",
            bold=True,
            size_hint_y=None,
            height=64,
            background_normal="",
            background_color=(0.05, 0.55, 0.25, 1),
            color=(1, 1, 1, 1),
        )
        scan_btn.bind(on_press=lambda _: self.on_open_tool("port_scanner", "أداة فحص"))
        buttons_box.add_widget(scan_btn)

        # 5 أزرار إضافية مكتوب فوقها قيد صيانة
        for i in range(1, 6):
            maint_btn = Button(
                text=f"btn_is under maintenance{i + 1}",
                font_size="16sp",
                size_hint_y=None,
                height=60,
                background_normal="",
                background_color=(0.14, 0.14, 0.14, 1),
                color=(0.75, 0.75, 0.75, 1),
            )
            maint_btn.bind(on_press=lambda _, idx=i + 1: self.on_maintenance(f"btn {idx}"))
            buttons_box.add_widget(maint_btn)

        scroll.add_widget(buttons_box)
        self.add_widget(scroll)

    def _update_bg(self, instance, value):
        self._bg_rect.pos = instance.pos
        self._bg_rect.size = instance.size