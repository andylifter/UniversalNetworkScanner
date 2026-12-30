"""
Настройки приложения Ping Scanner 
Все константы, которые могут меняться при настройке/развёртывании,
собраны здесь. 
"""

# ============================================================
#  ШРИФТЫ
# ============================================================

FONT_UI_FAMILY       = '"Segoe UI", "DejaVu Sans", Arial, sans-serif'
FONT_RESULT_FAMILY   = 'Consolas, "DejaVu Sans Mono", "Courier New", monospace'

FONT_UI_PX           = 14   # базовый: метки, поля, чекбоксы, группы
FONT_BUTTON_PX       = 15   # кнопки
FONT_RESULT_PX       = 18   # поле результатов (моноширинное)
FONT_HINT_DELTA      = -2   # подсказка = FONT_UI_PX + это значение
FONT_GROUPBOX_PX     = 18 

FONT_GROUPBOX_WEIGHT = 600  # жирность заголовка группы
FONT_BUTTON_WEIGHT   = 600  # жирность кнопок

# ============================================================
#  МАСШТАБИРОВАНИЕ
# ============================================================

SCALE_MIN            = 0.75
SCALE_MAX            = 2.00
SCALE_DEBOUNCE_MS    = 120

# ============================================================
#  ОКНО
# ============================================================

WINDOW_TITLE   = "IP Scanner — проверка доступности"
WINDOW_X       = 120
WINDOW_Y       = 120
WINDOW_WIDTH   = 800
WINDOW_HEIGHT  = 640
WINDOW_MIN_W   = 580
WINDOW_MIN_H   = 440

# ============================================================
#  ОТСТУПЫ И РАЗМЕРЫ ВИДЖЕТОВ
# ============================================================

LAYOUT_MARGIN        = 14
LAYOUT_SPACING       = 10
OPTIONS_SPACING      = 14

LINEEDIT_PADDING     = 7
SPINBOX_PAD_V        = 4
SPINBOX_PAD_H        = 6
SPINBOX_MIN_WIDTH    = 70

BUTTON_PAD_V         = 6
BUTTON_PAD_H         = 14
BUTTON_MIN_HEIGHT    = 36

RESULT_PADDING       = 6
PROGRESS_HEIGHT      = 22

RADIUS_SMALL         = 4
RADIUS_LARGE         = 6

GROUPBOX_MARGIN_TOP  = 12
GROUPBOX_PADDING_TOP = 10
GROUPBOX_TITLE_LEFT  = 10

# ============================================================
#  ЦВЕТА ИНТЕРФЕЙСА  
# ============================================================

# Фон всего окна
COLOR_APP_BG             = "#2b2b2b"

# Основной и вспомогательный текст
COLOR_TEXT_PRIMARY       = "#e0e0e0"
COLOR_TEXT_MUTED         = "#909090"     # подсказка под полем ввода
COLOR_TEXT_DISABLED      = "#666666"

# Акцент (зелёный): фокус, заголовок группы, прогресс
COLOR_ACCENT             = "#4CAF50"
COLOR_ACCENT_HOVER       = "#45a049"
COLOR_ACCENT_DISABLED    = "#2d4a2f"     # приглушённый зелёный на тёмном фоне

# Опасность (красный): стоп-кнопка, недоступные
COLOR_DANGER             = "#f44336"
COLOR_DANGER_HOVER       = "#da190b"
COLOR_DANGER_DISABLED    = "#4a2d2b"     # приглушённый красный

# Поля ввода, спинбоксы, обычные кнопки
COLOR_WIDGET_BG          = "#3c3f41"
COLOR_WIDGET_BORDER      = "#555555"
COLOR_WIDGET_DISABLED_BG = "#2b2b2b"     # «пустое» поле в выключенном состоянии

# Группы
COLOR_GROUPBOX_BORDER    = "#454545"

# Обычные (не акцентные) кнопки
COLOR_BUTTON_HOVER       = "#4a4a4a"
COLOR_BUTTON_DISABLED_BG = "#333333"
COLOR_BUTTON_DISABLED_FG = "#666666"

# ============================================================
#  ЦВЕТА ПОЛЯ РЕЗУЛЬТАТОВ
# ============================================================

COLOR_RESULT_BG     = "#1e1e1e"
COLOR_RESULT_FG     = "#d4d4d4"
COLOR_RESULT_BORDER = "#333333"
COLOR_RESULT_OK     = "#4CAF50"
COLOR_RESULT_FAIL   = "#f44336"
COLOR_RESULT_DUP    = "#FAEE03"   # жёлтый — дубли IP/MAC

# ============================================================
#  PING
# ============================================================

PING_DEFAULT_TIMEOUT = 3    # сек, значение спинбокса по умолчанию
PING_TIMEOUT_MIN     = 1
PING_TIMEOUT_MAX     = 30

PING_DEFAULT_WORKERS = 50   # одновременных пингов
PING_WORKERS_MIN     = 1
PING_WORKERS_MAX     = 200

PING_EXTRA_TIMEOUT   = 2    # запас subprocess.run сверх таймаута ping

# ============================================================
#  ОГРАНИЧЕНИЯ
# ============================================================

MAX_TARGETS       = 65536   # максимум адресов на запуск
CONFIRM_THRESHOLD = 1000    # запрос подтверждения сверх этого числа

# ============================================================
#  ЗАКРЫТИЕ ОКНА
# ============================================================

CLOSE_EXTRA_WAIT     = 5     # +N сек к таймауту пинга при закрытии
CLOSE_TERMINATE_WAIT = 1000  # мс после terminate()

# ============================================================
#  ОБНАРУЖЕНИЕ СЕТЕЙ
# ============================================================

DISCOVERY_DEFAULT_PREFIX = 24   # если у интерфейса нет маски (редко)