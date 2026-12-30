# IP Scanner — проверка доступности

![Скриншот приложения](docs/screenshot.png)

[⬇ Скачать PingScanner.exe (Windows)](https://github.com/andylifter/UniversalNetworkScanner/releases/latest)

Кроссплатформенное GUI-приложение для проверки доступности IP-адресов в локальных и маршрутизируемых сетях. Поддерживает CIDR, диапазоны и списки адресов, определяет MAC-адреса доступных хостов, подсвечивает дубли IP/MAC и умеет обнаруживать доступные сети.

## Возможности

- **Проверка целей** в форматах:
  - одиночный IP: `192.168.1.1`
  - CIDR: `192.168.1.0/24`
  - диапазон: `192.168.3.10 - 192.168.3.50`
  - список через запятую или перенос строки
- **Параллельный ping** (число потоков настраивается, по умолчанию 50).
- **IPv4 и IPv6** (ping-команда выбирается под ОС).
- **MAC-адреса** доступных хостов через ARP/neighbour-таблицу, с кроссплатформенным fallback (`arp -a` / `arp -n` / `ip neigh`). Определяются только для локальных IPv4.
- **Подсветка дублей**: строки с повторяющимися IP или MAC выделяются жёлтым, в начале вывода формируется отдельный блок «Конфликты».
- **Фильтр** «Показывать только доступные».
- **Сортировка** по IP.
- **Сохранение** результатов в `.txt` (utf-8-sig).
- **Обнаружение сетей**: локальные подсети (по активным интерфейсам) и маршрутизируемые (по таблице маршрутов ОС).
- **Масштабирование интерфейса**: шрифты и элементы пропорционально меняются при изменении размера окна.
- **Кроссплатформенность**: Windows, Linux, macOS.

## Запуск из исходников

Требуется Python 3.9+.

    pip install -r requirements.txt
    python main.py

## Сборка в исполняемый файл

Сборка выполняется через PyInstaller. Сначала установите его:

    pip install pyinstaller

### Windows → .exe

1. Убедитесь, что `app.ico` лежит рядом с `main.py` (используется как иконка окна и exe).
2. Соберите onefile-сборку:

       pyinstaller --noconfirm --clean --windowed --onefile ^
           --name PingScanner ^
           --icon app.ico ^
           --add-data "app.ico;." ^
           --collect-submodules getmac ^
           main.py

   - `--windowed` — без консольного окна.
   - `--onefile` — один `.exe` (медленнее стартует, но удобнее распространять). Если нужен быстрый старт — уберите `--onefile`, получится папка `dist/PingScanner/`.
   - `--collect-submodules getmac` — обязательно, иначе `getmac` не попадёт в сборку и MAC-адреса перестанут определяться.
   - `--add-data "app.ico;."` — кладёт иконку внутрь сборки; `gui.py` ищет её через `_resource_path("app.ico")`.

3. Готовый файл — `dist/PingScanner.exe`.

### Linux → исполняемый файл

На Linux PyInstaller собирает ELF-бинарник (не `.exe`), носящий имя `PingScanner` без расширения.

    pyinstaller --noconfirm --clean --windowed --onefile \
        --name PingScanner \
        --add-data "app.ico:." \
        --collect-submodules getmac \
        main.py

Готовый файл — `dist/PingScanner`. Сделайте его исполняемым, если права потерялись:

    chmod +x dist/PingScanner

> **Важно:** бинарник, собранный на Linux, работает только на Linux с совместимой glibc. Для распространения между дистрибутивами собирайте на более старом дистрибутиве (например, Ubuntu 20.04) или используйте AppImage.

### macOS → .app

    pyinstaller --noconfirm --clean --windowed --onefile \
        --name PingScanner \
        --icon app.ico \
        --add-data "app.ico:." \
        --collect-submodules getmac \
        main.py

Готовый бандл — `dist/PingScanner.app`. Для распространения потребуется подпись и нотаризация (иначе Gatekeeper заблокирует запуск).

### Сборка через .spec-файл

Если вы хотите зафиксировать параметры сборки, сгенерируйте spec один раз:

    pyi-makespec --windowed --onefile --name PingScanner main.py

и далее правьте `PingScanner.spec`, после чего собирайте:

    pyinstaller PingScanner.spec --clean

В `.spec` обязательно проверьте:

- `hiddenimports` содержит `collect_submodules('getmac')`;
- `datas` содержит `('app.ico', '.')`;
- `icon='app.ico'` (для Windows/macOS).

## Структура проекта

    ping_scanner/
    ├── settings.py          ← все константы
    ├── parser.py            ← разбор ввода пользователя → список IP
    ├── scanner.py           ← ping + фоновый QThread-воркер
    ├── network_discovery.py ← обнаружение локальных и маршрутизируемых сетей
    ├── styles.py            ← сборка QSS из констант settings.py
    ├── result_view.py       ← поле результатов: рендер, дубли, конфликты
    ├── gui.py               ← окно, элементы управления, масштабирование
    └── main.py              ← точка входа

## Зависимости

- Python 3.9+
- PyQt5
- getmac
- (для сборки) pyinstaller

## Примечания

- `MAX_TARGETS` ограничивает максимальное число адресов за один запуск (по умолчанию 65 536).
- При числе целей больше `CONFIRM_THRESHOLD` (1000) запрашивается подтверждение.
- Для маршрутизируемых сетей MAC-адреса не определяются — ARP/neighbour-таблица видит только локальный сегмент.
- На Linux для `ping` может потребоваться `CAP_NET_RAW` или запуск от root, если в системе отключён `ping_group_range` для непривилегированных пользователей. Обычно современные дистрибутивы это уже настроили.

## Лицензия

MIT — см. файл [LICENSE](LICENSE).