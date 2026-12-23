# -*- coding: utf-8 -*-
import json
import os

from kivy.app import App
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.graphics import Color, Line, RoundedRectangle
from kivy.metrics import dp, sp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.dropdown import DropDown
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.scrollview import ScrollView
from kivy.uix.spinner import Spinner, SpinnerOption
from kivy.uix.textinput import TextInput
from kivy.utils import get_color_from_hex, platform

# Настройка клавиатуры на Android (поднимает экран, не перекрывая поле ввода)
Window.softinput_mode = 'below_target'

# Для удобного предпросмотра на ПК (на телефоне и в Pydroid 3 не применяется)
if platform not in ('android', 'ios'):
    Window.size = (400, 780)


def get_android_safe_insets_px():
    """Возвращает (top_px, bottom_px) для Android 15/16 edge-to-edge (API 35+)."""
    if platform != 'android':
        return 0, 0
    try:
        from jnius import autoclass

        PythonActivity = autoclass('org.kivy.android.PythonActivity')
        activity = PythonActivity.mActivity
        if activity is None:
            return 0, 0

        # В Pydroid 3 со старым targetSdk Android сам отступает от статус-бара
        if activity.getApplicationInfo().targetSdkVersion < 35:
            return 0, 0

        top_px = 0
        bottom_px = 0
        decor = activity.getWindow().getDecorView()
        insets = decor.getRootWindowInsets() if decor is not None else None
        if insets is not None:
            try:
                WindowInsetsType = autoclass('android.view.WindowInsets$Type')
                mask_top = (
                    WindowInsetsType.statusBars()
                    | WindowInsetsType.displayCutout()
                )
                top_px = int(insets.getInsets(mask_top).top)
                bottom_px = int(
                    insets.getInsets(WindowInsetsType.navigationBars()).bottom
                )
            except Exception:
                try:
                    top_px = int(insets.getSystemWindowInsetTop())
                    bottom_px = int(insets.getSystemWindowInsetBottom())
                except Exception:
                    pass

        res = activity.getResources()
        if top_px <= 0:
            res_id = res.getIdentifier('status_bar_height', 'dimen', 'android')
            if res_id > 0:
                top_px = int(res.getDimensionPixelSize(res_id))
        if bottom_px <= 0:
            res_id = res.getIdentifier('navigation_bar_height', 'dimen', 'android')
            if res_id > 0:
                bottom_px = int(res.getDimensionPixelSize(res_id))

        return max(0, top_px), max(0, bottom_px)
    except Exception:
        return int(dp(36)), int(dp(16))


# Справочник данных ПК-150 (ровно 23 позиции): (подпись для Spinner, сек/м)
PIPE_DATA = [
    ("20 мм (0.23 сек/м)", 0.23),
    ("32 мм (0.22 сек/м)", 0.22),
    ("38 мм (0.34 сек/м)", 0.34),
    ("45 мм (0.32 сек/м)", 0.32),
    ("57 мм (0.38 сек/м)", 0.38),
    ("76 мм (0.48 сек/м)", 0.48),
    ("89 мм (0.54 сек/м)", 0.54),
    ("108 мм (0.88 сек/м)", 0.88),
    ("114 мм (0.84 сек/м)", 0.84),
    ("133 мм (1.02 сек/м)", 1.02),
    ("159 мм, вар. 1 (1.14 сек/м)", 1.14),
    ("159 мм, вар. 2 (1.64 сек/м)", 1.64),
    ("219 мм, вар. 1 (1.54 сек/м)", 1.54),
    ("219 мм, вар. 2 (2.40 сек/м)", 2.40),
    ("273 мм (2.57 сек/м)", 2.57),
    ("325 мм (2.87 сек/м)", 2.87),
    ("377 мм (3.26 сек/м)", 3.26),
    ("426 мм, вар. 1 (3.83 сек/м)", 3.83),
    ("426 мм, вар. 2 (6.68 сек/м)", 6.68),
    ("530 мм (6.53 сек/м)", 6.53),
    ("720 мм (8.22 сек/м)", 8.22),
    ("820 мм (9.04 сек/м)", 9.04),
    ("920 мм (9.76 сек/м)", 9.76),
]

PIPE_RATE_MAP = dict(PIPE_DATA)
PIPE_LABELS = [item[0] for item in PIPE_DATA]

# Палитры тёмной и светлой тем
THEMES = {
    'dark': {
        'name': 'dark',
        'toggle_text': 'Светлая',
        'bg': '#0D0F14',
        'card': '#181C24',
        'card_border': '#2A303E',
        'header_card': '#141923',
        'header_border': '#2563EB',
        'text': '#FFFFFF',
        'text_muted': '#9CA3AF',
        'input_bg': '#0B0E14',
        'input_border': '#374151',
        'spinner_bg': '#222836',
        'spinner_down': '#2F374A',
        'dropdown_bg': '#1B202B',
        'dropdown_item': '#222836',
        'accent': '#2563EB',
        'accent_down': '#1D4ED8',
        'accent_text': '#FFFFFF',
        'result': '#60A5FA',
        'subtotal_bg': '#1E293B',
        'subtotal_text': '#93C5FD',
        'danger': '#DC2626',
        'danger_soft': '#2B1618',
        'danger_text': '#FCA5A5',
        'secondary': '#232936',
        'secondary_down': '#323A4D',
        'secondary_text': '#E5E7EB',
    },
    'light': {
        'name': 'light',
        'toggle_text': 'Тёмная',
        'bg': '#F3F5F8',
        'card': '#FFFFFF',
        'card_border': '#DCE2EC',
        'header_card': '#FFFFFF',
        'header_border': '#2563EB',
        'text': '#111827',
        'text_muted': '#6B7280',
        'input_bg': '#EDF1F7',
        'input_border': '#CBD5E1',
        'spinner_bg': '#EFF3F8',
        'spinner_down': '#E2E8F0',
        'dropdown_bg': '#FFFFFF',
        'dropdown_item': '#F8FAFC',
        'accent': '#2563EB',
        'accent_down': '#1D4ED8',
        'accent_text': '#FFFFFF',
        'result': '#1D4ED8',
        'subtotal_bg': '#EFF6FF',
        'subtotal_text': '#1E40AF',
        'danger': '#DC2626',
        'danger_soft': '#FEE2E2',
        'danger_text': '#B91C1C',
        'secondary': '#E5E9F0',
        'secondary_down': '#D5DCE6',
        'secondary_text': '#1F2937',
    },
}


def hex_rgba(hex_color):
    return list(get_color_from_hex(hex_color))


class RoundedPanel(BoxLayout):
    """Контейнер со скруглённым фоном и аккуратной рамкой."""

    def __init__(self, radius=14, border_width=1.0, **kwargs):
        super().__init__(**kwargs)
        self._radius = dp(radius)
        self._border_width = dp(border_width)

        with self.canvas.before:
            self._bg_color_inst = Color(*hex_rgba('#181C24'))
            self._bg_rect = RoundedRectangle(
                pos=self.pos, size=self.size, radius=[self._radius]
            )
            self._border_color_inst = Color(*hex_rgba('#2A303E'))
            self._border_line = Line(
                rounded_rectangle=(
                    self.x, self.y, max(1, self.width), max(1, self.height),
                    min(self._radius, 1),
                ),
                width=self._border_width,
            )

        self.bind(pos=self._update_canvas, size=self._update_canvas)

    def _update_canvas(self, *args):
        w = max(0, self.width)
        h = max(0, self.height)
        r = min(self._radius, w / 2.0, h / 2.0) if (w > 0 and h > 0) else 0
        self._bg_rect.pos = self.pos
        self._bg_rect.size = (w, h)
        self._bg_rect.radius = [r]
        if w > 0 and h > 0:
            self._border_line.rounded_rectangle = (self.x, self.y, w, h, r)

    def set_colors(self, bg_hex, border_hex, border_width=None):
        self._bg_color_inst.rgba = hex_rgba(bg_hex)
        self._border_color_inst.rgba = hex_rgba(border_hex)
        if border_width is not None:
            self._border_line.width = dp(border_width)
        self.canvas.ask_update()


class RoundedButton(Button):
    """Плоская кнопка со скруглением и плавным откликом на нажатие."""

    def __init__(self, radius=12, **kwargs):
        super().__init__(**kwargs)
        self.background_normal = ''
        self.background_down = ''
        self.background_disabled_normal = ''
        self.background_color = (0, 0, 0, 0)
        self._radius = dp(radius)
        self._normal_rgba = hex_rgba('#2563EB')
        self._down_rgba = hex_rgba('#1D4ED8')

        with self.canvas.before:
            self._bg_color_inst = Color(*self._normal_rgba)
            self._bg_rect = RoundedRectangle(
                pos=self.pos, size=self.size, radius=[self._radius]
            )
            self._border_color_inst = Color(0, 0, 0, 0)
            self._border_line = Line(
                rounded_rectangle=(
                    self.x, self.y, max(1, self.width), max(1, self.height),
                    min(self._radius, 1),
                ),
                width=dp(1),
            )

        self.bind(
            pos=self._update_canvas,
            size=self._update_canvas,
            state=self._update_state_color,
        )

    def _update_canvas(self, *args):
        w = max(0, self.width)
        h = max(0, self.height)
        r = min(self._radius, w / 2.0, h / 2.0) if (w > 0 and h > 0) else 0
        self._bg_rect.pos = self.pos
        self._bg_rect.size = (w, h)
        self._bg_rect.radius = [r]
        if w > 0 and h > 0:
            self._border_line.rounded_rectangle = (self.x, self.y, w, h, r)

    def _update_state_color(self, *args):
        self._bg_color_inst.rgba = (
            self._down_rgba if self.state == 'down' else self._normal_rgba
        )

    def set_palette(self, normal_hex, down_hex, text_hex, border_hex=None):
        self._normal_rgba = hex_rgba(normal_hex)
        self._down_rgba = hex_rgba(down_hex)
        self.color = hex_rgba(text_hex)
        self._border_color_inst.rgba = (
            hex_rgba(border_hex) if border_hex else (0, 0, 0, 0)
        )
        self._update_state_color()


class ThemedSpinnerOption(SpinnerOption):
    """Элемент выпадающего списка диаметров с поддержкой тем."""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.background_normal = ''
        self.background_down = ''
        self.font_size = sp(15)
        self.height = dp(48)
        self.halign = 'left'
        self.valign = 'middle'
        self.padding = (dp(14), 0)
        self.bind(size=self._update_text_size)
        self.apply_current_theme()

    def _update_text_size(self, *args):
        self.text_size = (max(0, self.width - dp(28)), self.height)

    def apply_current_theme(self):
        app = App.get_running_app()
        theme = app.theme if app else THEMES['dark']
        self.background_color = hex_rgba(theme['dropdown_item'])
        self.color = hex_rgba(theme['text'])


class ThemedDropDown(DropDown):
    """Выпадающий список с ограниченной высотой и прокруткой."""

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.max_height = min(dp(340), Window.height * 0.55)
        self.bar_width = dp(4)

        with self.canvas.before:
            self._bg_color_inst = Color(*hex_rgba('#1B202B'))
            self._bg_rect = RoundedRectangle(
                pos=self.pos, size=self.size, radius=[dp(8)]
            )
            self._border_color_inst = Color(*hex_rgba('#2A303E'))
            self._border_line = Line(
                rounded_rectangle=(
                    self.x, self.y, max(1, self.width), max(1, self.height), 1
                ),
                width=dp(1),
            )

        self.bind(pos=self._update_canvas, size=self._update_canvas)
        self.apply_current_theme()

    def _update_canvas(self, *args):
        w = max(0, self.width)
        h = max(0, self.height)
        r = min(dp(8), w / 2.0, h / 2.0) if (w > 0 and h > 0) else 0
        self._bg_rect.pos = self.pos
        self._bg_rect.size = (w, h)
        self._bg_rect.radius = [r]
        if w > 0 and h > 0:
            self._border_line.rounded_rectangle = (self.x, self.y, w, h, r)

    def apply_current_theme(self):
        app = App.get_running_app()
        theme = app.theme if app else THEMES['dark']
        self._bg_color_inst.rgba = hex_rgba(theme['dropdown_bg'])
        self._border_color_inst.rgba = hex_rgba(theme['card_border'])
        if self.container:
            for child in self.container.children:
                if hasattr(child, 'apply_current_theme'):
                    child.apply_current_theme()


class PipeSpinner(Spinner):
    """Крупный выпадающий список диаметров труб с векторной стрелкой справа."""

    def __init__(self, **kwargs):
        kwargs.setdefault('dropdown_cls', ThemedDropDown)
        kwargs.setdefault('option_cls', ThemedSpinnerOption)
        super().__init__(**kwargs)
        self.background_normal = ''
        self.background_down = ''
        self.background_color = (0, 0, 0, 0)
        self.font_size = sp(15)
        self.bold = True
        self.halign = 'left'
        self.valign = 'middle'
        self.shorten = True
        self.shorten_from = 'right'
        self.padding = (dp(14), 0)

        self._normal_rgba = hex_rgba('#222836')
        self._down_rgba = hex_rgba('#2F374A')

        with self.canvas.before:
            self._bg_color_inst = Color(*self._normal_rgba)
            self._bg_rect = RoundedRectangle(
                pos=self.pos, size=self.size, radius=[dp(10)]
            )
            self._border_color_inst = Color(*hex_rgba('#374151'))
            self._border_line = Line(
                rounded_rectangle=(
                    self.x, self.y, max(1, self.width), max(1, self.height), 1
                ),
                width=dp(1),
            )
            self._arrow_color_inst = Color(*hex_rgba('#9CA3AF'))
            self._arrow_line = Line(
                points=[0, 0, 0, 0, 0, 0],
                width=dp(1.8),
                cap='round',
                joint='round',
            )

        self.bind(
            pos=self._update_layout,
            size=self._update_layout,
            state=self._update_state_color,
        )

    def _update_layout(self, *args):
        w = max(0, self.width)
        h = max(0, self.height)
        r = min(dp(10), w / 2.0, h / 2.0) if (w > 0 and h > 0) else 0
        self._bg_rect.pos = self.pos
        self._bg_rect.size = (w, h)
        self._bg_rect.radius = [r]
        if w > 0 and h > 0:
            self._border_line.rounded_rectangle = (self.x, self.y, w, h, r)
            cx = self.right - dp(20)
            cy = self.center_y
            s = dp(5)
            self._arrow_line.points = [
                cx - s, cy + s * 0.55,
                cx, cy - s * 0.55,
                cx + s, cy + s * 0.55,
            ]
        self.text_size = (max(dp(40), w - dp(48)), h)

    def _update_state_color(self, *args):
        self._bg_color_inst.rgba = (
            self._down_rgba if self.state == 'down' else self._normal_rgba
        )

    def apply_theme(self, theme):
        self._normal_rgba = hex_rgba(theme['spinner_bg'])
        self._down_rgba = hex_rgba(theme['spinner_down'])
        self._border_color_inst.rgba = hex_rgba(theme['input_border'])
        self._arrow_color_inst.rgba = hex_rgba(theme['text_muted'])
        self.color = hex_rgba(theme['text'])
        self._update_state_color()
        if self._dropdown is not None and hasattr(
            self._dropdown, 'apply_current_theme'
        ):
            self._dropdown.apply_current_theme()


class LengthInput(TextInput):
    """
    Максимально надёжное поле ввода длины:
    - непрозрачный фон (без прозрачных обёрток и без кастомного canvas)
    - цифровая клавиатура (input_type='number')
    - поддержка точки (.) и запятой (,)
    """

    def __init__(self, theme, **kwargs):
        super().__init__(
            multiline=False,
            input_type='number',
            keyboard_suggestions=False,
            write_tab=False,
            halign='left',
            background_normal='',
            background_active='',
            background_disabled_normal='',
            background_color=hex_rgba(theme['input_bg']),
            foreground_color=hex_rgba(theme['text']),
            hint_text_color=hex_rgba(theme['text_muted']),
            cursor_color=hex_rgba(theme['accent']),
            selection_color=(*hex_rgba(theme['accent'])[:3], 0.35),
            cursor_width=dp(2),
            font_size=sp(17),
            padding=(dp(12), dp(12), dp(12), dp(10)),
            size_hint=(1, None),
            height=dp(48),
            **kwargs,
        )
        self.bind(text=self._ensure_drawn, focus=self._ensure_drawn)

    def _ensure_drawn(self, *args):
        self.scroll_y = 0
        if len(self.text) <= 12:
            self.scroll_x = 0
        self.canvas.ask_update()

    def insert_text(self, substring, from_undo=False):
        if not substring:
            return None
        sel_a = self.selection_from if self.selection_from is not None else 0
        sel_b = self.selection_to if self.selection_to is not None else 0
        sel_start = min(sel_a, sel_b)
        sel_end = max(sel_a, sel_b)
        remaining = self.text[:sel_start] + self.text[sel_end:]
        has_sep = ('.' in remaining) or (',' in remaining)

        filtered = []
        for ch in substring:
            if ch.isdigit():
                filtered.append(ch)
            elif ch in ('.', ',') and not has_sep:
                filtered.append(ch)
                has_sep = True

        if not filtered:
            return None
        return super().insert_text(''.join(filtered), from_undo=from_undo)

    def get_value(self):
        raw = self.text.strip().replace(',', '.')
        if not raw or raw == '.':
            return 0.0
        try:
            value = float(raw)
            return value if value >= 0 else 0.0
        except ValueError:
            return 0.0

    def apply_theme(self, theme):
        self.background_color = hex_rgba(theme['input_bg'])
        self.foreground_color = hex_rgba(theme['text'])
        self.hint_text_color = hex_rgba(theme['text_muted'])
        self.cursor_color = hex_rgba(theme['accent'])
        self.selection_color = (*hex_rgba(theme['accent'])[:3], 0.35)
        self._ensure_drawn()


class SectionCard(RoundedPanel):
    """Карточка одного участка трубы."""

    def __init__(
        self,
        index,
        theme,
        on_change,
        on_remove,
        on_input_focus=None,
        default_label=None,
        **kwargs,
    ):
        super().__init__(
            orientation='vertical',
            radius=14,
            border_width=1.0,
            padding=dp(12),
            spacing=dp(10),
            size_hint_y=None,
            height=dp(180),
            **kwargs,
        )
        self._theme = theme
        self.on_change = on_change
        self.on_remove = on_remove
        self.on_input_focus = on_input_focus

        # Верхняя строка: номер участка, итог участка, кнопка удаления
        self.top_row = BoxLayout(
            orientation='horizontal',
            size_hint_y=None,
            height=dp(36),
            spacing=dp(8),
        )

        self.title_lbl = Label(
            text=f'Участок {index}',
            font_size=sp(16),
            bold=True,
            halign='left',
            valign='middle',
            size_hint=(None, 1),
            width=dp(96),
        )
        self.title_lbl.bind(size=lambda w, s: setattr(w, 'text_size', s))

        self.subtotal_box = RoundedPanel(
            radius=8,
            border_width=0.5,
            size_hint=(1, 1),
            padding=(dp(8), 0),
        )
        self.subtotal_lbl = Label(
            text='0.00 сек',
            font_size=sp(12),
            bold=True,
            halign='center',
            valign='middle',
            shorten=True,
        )
        self.subtotal_lbl.bind(size=lambda w, s: setattr(w, 'text_size', s))
        self.subtotal_box.add_widget(self.subtotal_lbl)

        self.delete_btn = RoundedButton(
            text='Удалить',
            radius=8,
            font_size=sp(13),
            bold=True,
            size_hint=(None, 1),
            width=dp(74),
        )
        self.delete_btn.bind(on_release=lambda *_: self.on_remove(self))

        self.top_row.add_widget(self.title_lbl)
        self.top_row.add_widget(self.subtotal_box)
        self.top_row.add_widget(self.delete_btn)

        # Строка выбора диаметра (на всю ширину карточки)
        self.spinner = PipeSpinner(
            text=default_label if default_label else PIPE_LABELS[0],
            values=PIPE_LABELS,
            size_hint_y=None,
            height=dp(48),
        )
        self.spinner.bind(text=lambda *_: self.on_change())

        # Строка ввода длины (прямой непрозрачный TextInput)
        length_row = BoxLayout(
            orientation='horizontal',
            size_hint_y=None,
            height=dp(48),
            spacing=dp(8),
        )

        self.length_lbl = Label(
            text='Длина, м:',
            font_size=sp(15),
            bold=True,
            halign='left',
            valign='middle',
            size_hint=(None, 1),
            width=dp(78),
        )
        self.length_lbl.bind(size=lambda w, s: setattr(w, 'text_size', s))

        self.length_input = LengthInput(
            theme=theme,
            hint_text='12.5 или 12,5',
        )
        self.length_input.bind(text=lambda *_: self.on_change())
        self.length_input.bind(focus=self._handle_focus)

        length_row.add_widget(self.length_lbl)
        length_row.add_widget(self.length_input)

        self.add_widget(self.top_row)
        self.add_widget(self.spinner)
        self.add_widget(length_row)

        self.apply_theme(theme)

    def _handle_focus(self, instance, focused):
        if focused and self.on_input_focus:
            self.on_input_focus(self)

    def set_index(self, index):
        self.title_lbl.text = f'Участок {index}'

    def set_deletable(self, can_delete):
        self.delete_btn.disabled = not can_delete
        if can_delete:
            if self.delete_btn.parent is None:
                self.top_row.add_widget(self.delete_btn)
            self.delete_btn.opacity = 1.0
            self.delete_btn.width = dp(74)
        else:
            if self.delete_btn.parent is not None:
                self.top_row.remove_widget(self.delete_btn)

    def calculate(self):
        rate = PIPE_RATE_MAP.get(self.spinner.text, 0.0)
        length = self.length_input.get_value()
        sec = rate * length
        if length > 0:
            self.subtotal_lbl.text = f'{length:g} м • {sec:.2f} сек'
        else:
            self.subtotal_lbl.text = '0.00 сек'
        return length, sec

    def apply_theme(self, theme):
        self._theme = theme
        self.set_colors(theme['card'], theme['card_border'], border_width=1.0)
        self.title_lbl.color = hex_rgba(theme['text'])
        self.length_lbl.color = hex_rgba(theme['text_muted'])
        self.subtotal_box.set_colors(
            theme['subtotal_bg'], theme['subtotal_bg'], border_width=0.5
        )
        self.subtotal_lbl.color = hex_rgba(theme['subtotal_text'])
        self.delete_btn.set_palette(
            theme['danger_soft'],
            theme['danger'],
            theme['danger_text'],
        )
        self.spinner.apply_theme(theme)
        self.length_input.apply_theme(theme)


class PPUCalculatorRoot(BoxLayout):
    """Главный экран приложения."""

    def __init__(self, app_ref, **kwargs):
        top_inset, bottom_inset = get_android_safe_insets_px()
        super().__init__(
            orientation='vertical',
            padding=(dp(10), dp(10) + top_inset, dp(10), dp(10) + bottom_inset),
            spacing=dp(8),
            **kwargs,
        )
        self.app_ref = app_ref
        self.sections = []

        # === Верхняя панель с названием и кнопкой смены темы ===
        top_bar = BoxLayout(
            orientation='horizontal',
            size_hint_y=None,
            height=dp(48),
            spacing=dp(8),
        )

        title_col = BoxLayout(orientation='vertical', spacing=dp(2))
        self.app_title_lbl = Label(
            text='Калькулятор ППУ • ПК-150',
            font_size=sp(17),
            bold=True,
            halign='left',
            valign='bottom',
            shorten=True,
            size_hint_y=0.56,
        )
        self.app_title_lbl.bind(size=lambda w, s: setattr(w, 'text_size', s))
        self.app_subtitle_lbl = Label(
            text='Время заливки трубы',
            font_size=sp(12),
            halign='left',
            valign='top',
            shorten=True,
            size_hint_y=0.44,
        )
        self.app_subtitle_lbl.bind(size=lambda w, s: setattr(w, 'text_size', s))
        title_col.add_widget(self.app_title_lbl)
        title_col.add_widget(self.app_subtitle_lbl)

        self.theme_btn = RoundedButton(
            text='Светлая',
            radius=10,
            font_size=sp(13),
            bold=True,
            size_hint=(None, None),
            size=(dp(92), dp(40)),
            pos_hint={'center_y': 0.5},
        )
        self.theme_btn.bind(on_release=lambda *_: self.app_ref.toggle_theme())

        top_bar.add_widget(title_col)
        top_bar.add_widget(self.theme_btn)

        # === Закреплённая карточка итогового результата ===
        self.result_card = RoundedPanel(
            orientation='vertical',
            radius=16,
            border_width=1.5,
            padding=(dp(12), dp(10)),
            spacing=dp(2),
            size_hint_y=None,
            height=dp(96),
        )

        self.result_caption_lbl = Label(
            text='ИТОГОВОЕ ВРЕМЯ ЗАЛИВКИ',
            font_size=sp(11),
            bold=True,
            halign='center',
            valign='middle',
            size_hint_y=None,
            height=dp(18),
        )
        self.result_caption_lbl.bind(size=lambda w, s: setattr(w, 'text_size', s))

        self.total_time_lbl = Label(
            text='0.00 сек',
            font_size=sp(32),
            bold=True,
            halign='center',
            valign='middle',
            size_hint_y=None,
            height=dp(38),
        )
        self.total_time_lbl.bind(size=lambda w, s: setattr(w, 'text_size', s))

        self.summary_lbl = Label(
            text='Участков: 1  •  Общая длина: 0.00 м',
            font_size=sp(12),
            halign='center',
            valign='middle',
            size_hint_y=None,
            height=dp(20),
        )
        self.summary_lbl.bind(size=lambda w, s: setattr(w, 'text_size', s))

        self.result_card.add_widget(self.result_caption_lbl)
        self.result_card.add_widget(self.total_time_lbl)
        self.result_card.add_widget(self.summary_lbl)

        # === Панель действий наверху (всегда доступна поверх клавиатуры) ===
        actions_row = BoxLayout(
            orientation='horizontal',
            size_hint_y=None,
            height=dp(46),
            spacing=dp(10),
        )

        self.add_btn = RoundedButton(
            text='+ Добавить участок',
            radius=12,
            font_size=sp(15),
            bold=True,
            size_hint_x=0.64,
        )
        self.add_btn.bind(on_release=lambda *_: self.add_section(scroll_down=True))

        self.reset_btn = RoundedButton(
            text='Сбросить',
            radius=12,
            font_size=sp(15),
            bold=True,
            size_hint_x=0.36,
        )
        self.reset_btn.bind(on_release=lambda *_: self.reset_all())

        actions_row.add_widget(self.add_btn)
        actions_row.add_widget(self.reset_btn)

        # === Прокручиваемый список участков ===
        self.scroll_view = ScrollView(
            do_scroll_x=False,
            do_scroll_y=True,
            bar_width=dp(4),
            size_hint=(1, 1),
        )

        self.sections_grid = GridLayout(
            cols=1,
            spacing=dp(10),
            padding=(0, dp(2), 0, dp(6)),
            size_hint_y=None,
        )
        self.sections_grid.bind(
            minimum_height=self.sections_grid.setter('height')
        )
        self.scroll_view.add_widget(self.sections_grid)

        self.add_widget(top_bar)
        self.add_widget(self.result_card)
        self.add_widget(actions_row)
        self.add_widget(self.scroll_view)

        # Первый участок по умолчанию
        self.add_section(scroll_down=False)
        self.apply_theme(self.app_ref.theme)

        # Уточняем отступы после прикрепления окна Android
        if platform == 'android':
            Clock.schedule_once(self._update_safe_insets, 0.25)
            Clock.schedule_once(self._update_safe_insets, 0.8)

    def _update_safe_insets(self, dt=None):
        top_inset, bottom_inset = get_android_safe_insets_px()
        self.padding = (
            dp(10),
            dp(10) + top_inset,
            dp(10),
            dp(10) + bottom_inset,
        )

    def _on_section_focus(self, card):
        Clock.schedule_once(lambda dt: self._ensure_card_visible(card), 0.12)

    def _ensure_card_visible(self, card):
        if self.sections_grid.height > self.scroll_view.height:
            self.scroll_view.scroll_to(card, padding=dp(12))

    def _scroll_to_bottom(self, dt=None):
        if self.sections_grid.height > self.scroll_view.height:
            self.scroll_view.scroll_y = 0
        else:
            self.scroll_view.scroll_y = 1

    def add_section(self, scroll_down=False):
        card = SectionCard(
            index=len(self.sections) + 1,
            theme=self.app_ref.theme,
            on_change=self.recalculate,
            on_remove=self.remove_section,
            on_input_focus=self._on_section_focus,
        )
        self.sections.append(card)
        self.sections_grid.add_widget(card)
        card.apply_theme(self.app_ref.theme)
        self._refresh_indices()
        self.recalculate()

        if scroll_down:
            Clock.schedule_once(self._scroll_to_bottom, 0.1)

    def remove_section(self, card):
        if len(self.sections) <= 1:
            return
        if card in self.sections:
            self.sections.remove(card)
            self.sections_grid.remove_widget(card)
            self._refresh_indices()
            self.recalculate()

    def _refresh_indices(self):
        can_delete = len(self.sections) > 1
        for i, card in enumerate(self.sections, start=1):
            card.set_index(i)
            card.set_deletable(can_delete)

    def reset_all(self):
        for card in list(self.sections):
            self.sections_grid.remove_widget(card)
        self.sections.clear()
        self.add_section(scroll_down=False)
        Clock.schedule_once(
            lambda dt: setattr(self.scroll_view, 'scroll_y', 1), 0.05
        )

    def recalculate(self):
        total_time = 0.0
        total_length = 0.0
        for card in self.sections:
            length, sec = card.calculate()
            total_length += length
            total_time += sec

        self.total_time_lbl.text = f'{total_time:.2f} сек'
        self.summary_lbl.text = (
            f'Участков: {len(self.sections)}  •  '
            f'Общая длина: {total_length:.2f} м'
        )

    def apply_theme(self, theme):
        Window.clearcolor = hex_rgba(theme['bg'])

        self.app_title_lbl.color = hex_rgba(theme['text'])
        self.app_subtitle_lbl.color = hex_rgba(theme['text_muted'])

        self.theme_btn.text = theme['toggle_text']
        self.theme_btn.set_palette(
            theme['secondary'],
            theme['secondary_down'],
            theme['secondary_text'],
            border_hex=theme['card_border'],
        )

        self.result_card.set_colors(
            theme['header_card'],
            theme['header_border'],
            border_width=1.5,
        )
        self.result_caption_lbl.color = hex_rgba(theme['text_muted'])
        self.total_time_lbl.color = hex_rgba(theme['result'])
        self.summary_lbl.color = hex_rgba(theme['text_muted'])

        self.add_btn.set_palette(
            theme['accent'],
            theme['accent_down'],
            theme['accent_text'],
        )
        self.reset_btn.set_palette(
            theme['secondary'],
            theme['secondary_down'],
            theme['secondary_text'],
            border_hex=theme['card_border'],
        )

        for card in self.sections:
            card.apply_theme(theme)


class PPUCalculatorApp(App):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.title = 'Калькулятор ППУ ПК-150'
        self.theme_name = 'dark'
        self.theme = THEMES[self.theme_name]
        self.root_widget = None

    def _settings_path(self):
        return os.path.join(self.user_data_dir, 'settings.json')

    def _load_theme(self):
        try:
            path = self._settings_path()
            if os.path.exists(path):
                with open(path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                saved = data.get('theme')
                if saved in THEMES:
                    self.theme_name = saved
                    self.theme = THEMES[saved]
        except Exception:
            pass

    def _save_theme(self):
        try:
            os.makedirs(self.user_data_dir, exist_ok=True)
            with open(self._settings_path(), 'w', encoding='utf-8') as f:
                json.dump({'theme': self.theme_name}, f)
        except Exception:
            pass

    def toggle_theme(self):
        self.theme_name = 'light' if self.theme_name == 'dark' else 'dark'
        self.theme = THEMES[self.theme_name]
        self._save_theme()
        if self.root_widget:
            self.root_widget.apply_theme(self.theme)

    def build(self):
        self._load_theme()
        self.root_widget = PPUCalculatorRoot(self)
        return self.root_widget


if __name__ == '__main__':
    PPUCalculatorApp().run()
