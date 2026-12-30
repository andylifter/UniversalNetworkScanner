"""QSS-стили, собираемые из констант settings.py."""

from settings import (
    COLOR_APP_BG, COLOR_TEXT_PRIMARY, COLOR_TEXT_MUTED, COLOR_TEXT_DISABLED,
    COLOR_ACCENT, COLOR_ACCENT_HOVER, COLOR_ACCENT_DISABLED,
    COLOR_DANGER, COLOR_DANGER_HOVER, COLOR_DANGER_DISABLED,
    COLOR_WIDGET_BG, COLOR_WIDGET_BORDER, COLOR_WIDGET_DISABLED_BG,
    COLOR_GROUPBOX_BORDER,
    COLOR_BUTTON_HOVER, COLOR_BUTTON_DISABLED_BG, COLOR_BUTTON_DISABLED_FG,
    COLOR_RESULT_BG, COLOR_RESULT_FG, COLOR_RESULT_BORDER,
    FONT_UI_FAMILY, FONT_RESULT_FAMILY,
    FONT_UI_PX, FONT_BUTTON_PX, FONT_RESULT_PX, FONT_HINT_DELTA,
    FONT_GROUPBOX_WEIGHT, FONT_BUTTON_WEIGHT, FONT_GROUPBOX_PX,
    LINEEDIT_PADDING, SPINBOX_PAD_V, SPINBOX_PAD_H, SPINBOX_MIN_WIDTH,
    BUTTON_PAD_V, BUTTON_PAD_H, RESULT_PADDING, PROGRESS_HEIGHT,
    RADIUS_SMALL, RADIUS_LARGE,
    GROUPBOX_MARGIN_TOP, GROUPBOX_PADDING_TOP, GROUPBOX_TITLE_LEFT,
)


def _px(v, scale):
    """Пиксели с учётом масштаба (минимум 1)."""
    return max(1, round(v * scale))


def build_stylesheet(scale=1.0):
    """Собирает QSS из констант settings.py с учётом масштаба."""
    s = scale
    return f"""
        /* ---------- 1. UI-элементы ---------- */
        QWidget {{
            background-color: {COLOR_APP_BG};
            color: {COLOR_TEXT_PRIMARY};
            font-family: {FONT_UI_FAMILY};
            font-size: {_px(FONT_UI_PX, s)}px;
        }}

        QLabel {{
            font-family: {FONT_UI_FAMILY};
            font-size: {_px(FONT_UI_PX, s)}px;
            background-color: transparent;
        }}

        QLabel#hintLabel {{
            color: {COLOR_TEXT_MUTED};
            font-size: {_px(FONT_UI_PX + FONT_HINT_DELTA, s)}px;
        }}

        QCheckBox {{
            font-family: {FONT_UI_FAMILY};
            font-size: {_px(FONT_UI_PX, s)}px;
            spacing: {_px(6, s)}px;
        }}

        QLineEdit {{
            font-family: {FONT_UI_FAMILY};
            font-size: {_px(FONT_UI_PX, s)}px;
            padding: {_px(LINEEDIT_PADDING, s)}px;
            border: 1px solid {COLOR_WIDGET_BORDER};
            border-radius: {_px(RADIUS_SMALL, s)}px;
            background-color: {COLOR_WIDGET_BG};
        }}
        QLineEdit:focus    {{ border: 1px solid {COLOR_ACCENT}; }}
        QLineEdit:disabled {{
            background-color: {COLOR_WIDGET_DISABLED_BG};
            color: {COLOR_TEXT_DISABLED};
        }}

        QSpinBox {{
            font-family: {FONT_UI_FAMILY};
            font-size: {_px(FONT_UI_PX, s)}px;
            padding: {_px(SPINBOX_PAD_V, s)}px {_px(SPINBOX_PAD_H, s)}px;
            border: 1px solid {COLOR_WIDGET_BORDER};
            border-radius: {_px(RADIUS_SMALL, s)}px;
            background-color: {COLOR_WIDGET_BG};
            min-width: {_px(SPINBOX_MIN_WIDTH, s)}px;
        }}

        QGroupBox {{
            font-family: {FONT_UI_FAMILY};
            font-size: {_px(FONT_UI_PX, s)}px;
            font-weight: {FONT_GROUPBOX_WEIGHT};
            border: 1px solid {COLOR_GROUPBOX_BORDER};
            border-radius: {_px(RADIUS_LARGE, s)}px;
            margin-top: {_px(GROUPBOX_MARGIN_TOP, s)}px;
            padding-top: {_px(GROUPBOX_PADDING_TOP, s)}px;
            background-color: {COLOR_WIDGET_BG};
        }}
        QGroupBox::title {{
            subcontrol-origin: margin;
            left: {_px(GROUPBOX_TITLE_LEFT, s)}px;
            padding: 0 {_px(4, s)}px;
            color: {COLOR_ACCENT};
            font-size: {_px(FONT_GROUPBOX_PX, s)}px;
            font-weight: {FONT_GROUPBOX_WEIGHT};
        }}

        /* ---------- 2. Кнопки ---------- */
        QPushButton {{
            font-family: {FONT_UI_FAMILY};
            font-size: {_px(FONT_BUTTON_PX, s)}px;
            font-weight: {FONT_BUTTON_WEIGHT};
            padding: {_px(BUTTON_PAD_V, s)}px {_px(BUTTON_PAD_H, s)}px;
            border-radius: {_px(RADIUS_SMALL, s)}px;
            border: 1px solid {COLOR_WIDGET_BORDER};
            background-color: {COLOR_WIDGET_BG};
        }}
        QPushButton:hover:!disabled {{ background-color: {COLOR_BUTTON_HOVER}; }}
        QPushButton:disabled        {{
            color: {COLOR_BUTTON_DISABLED_FG};
            background-color: {COLOR_BUTTON_DISABLED_BG};
        }}

        QPushButton#startBtn {{
            background-color: {COLOR_ACCENT};
            color: #ffffff;
            border: none;
        }}
        QPushButton#startBtn:hover:!disabled {{ background-color: {COLOR_ACCENT_HOVER}; }}
        QPushButton#startBtn:disabled        {{
            background-color: {COLOR_ACCENT_DISABLED};
            color: #f0f0f0;
        }}

        QPushButton#stopBtn {{
            background-color: {COLOR_DANGER};
            color: #ffffff;
            border: none;
        }}
        QPushButton#stopBtn:hover:!disabled {{ background-color: {COLOR_DANGER_HOVER}; }}
        QPushButton#stopBtn:disabled        {{
            background-color: {COLOR_DANGER_DISABLED};
            color: #f0f0f0;
        }}

        /* ---------- 3. Поле результатов ---------- */
        QPlainTextEdit#resultText {{
            font-family: {FONT_RESULT_FAMILY};
            font-size: {_px(FONT_RESULT_PX, s)}px;
            background-color: {COLOR_RESULT_BG};
            color: {COLOR_RESULT_FG};
            border: 1px solid {COLOR_RESULT_BORDER};
            border-radius: {_px(RADIUS_SMALL, s)}px;
            padding: {_px(RESULT_PADDING, s)}px;
        }}

        /* ---------- 4. Прогресс-бар ---------- */
        QProgressBar {{
            border: 1px solid {COLOR_WIDGET_BORDER};
            border-radius: {_px(RADIUS_SMALL, s)}px;
            text-align: center;
            height: {_px(PROGRESS_HEIGHT, s)}px;
            background-color: {COLOR_WIDGET_BG};
        }}
        QProgressBar::chunk {{
            background-color: {COLOR_ACCENT};
            border-radius: {_px(RADIUS_SMALL - 1, s)}px;
        }}
    """

