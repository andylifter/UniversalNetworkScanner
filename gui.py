"""Графический интерфейс."""

import os
import sys
import ipaddress
from PyQt5.QtGui import QIcon
from scanner import PingWorker
from PyQt5.QtCore import QTimer
from parser import parse_targets
from result_view import ResultView
from styles import build_stylesheet
from network_discovery import (discover_local_networks, discover_routed_networks)
from PyQt5.QtWidgets import (QApplication, QWidget, QVBoxLayout, QHBoxLayout, QLineEdit, 
QPushButton, QProgressBar, QLabel, QMessageBox, QFileDialog, QSpinBox, QCheckBox, QGroupBox)
from settings import (WINDOW_TITLE, WINDOW_X, WINDOW_Y, WINDOW_WIDTH, WINDOW_HEIGHT, WINDOW_MIN_W, 
WINDOW_MIN_H, LAYOUT_MARGIN, LAYOUT_SPACING, OPTIONS_SPACING, BUTTON_MIN_HEIGHT, PING_DEFAULT_TIMEOUT, 
PING_TIMEOUT_MIN, PING_TIMEOUT_MAX, PING_DEFAULT_WORKERS, PING_WORKERS_MIN, PING_WORKERS_MAX, CONFIRM_THRESHOLD,
CLOSE_EXTRA_WAIT, CLOSE_TERMINATE_WAIT, SCALE_MIN, SCALE_MAX, SCALE_DEBOUNCE_MS)


def _resource_path(name):
    """Путь к ресурсу: в собранном exe — из _MEIPASS, иначе — рядом с файлом."""
    if hasattr(sys, '_MEIPASS'):
        return os.path.join(sys._MEIPASS, name)
    return os.path.join(os.path.dirname(__file__), name)


class PingApp(QWidget):
    def __init__(self):
        super().__init__()
        self.worker = None
        self.results = []
        self._scale = 1.0
        self._resize_timer = QTimer(self)
        self._resize_timer.setSingleShot(True)
        self._resize_timer.timeout.connect(self._apply_scale_from_window)
        self._init_ui()
        self._apply_scale(1.0)

    def _init_ui(self):
        self.setWindowTitle(WINDOW_TITLE)
        icon_path = _resource_path("app.ico")
        if os.path.exists(icon_path):
            self.setWindowIcon(QIcon(icon_path))
        self.setGeometry(WINDOW_X, WINDOW_Y, WINDOW_WIDTH, WINDOW_HEIGHT)
        self.setMinimumSize(WINDOW_MIN_W, WINDOW_MIN_H)

        root = QVBoxLayout()
        root.setSpacing(LAYOUT_SPACING)
        root.setContentsMargins(LAYOUT_MARGIN, LAYOUT_MARGIN,
                                LAYOUT_MARGIN, LAYOUT_MARGIN)

        # --- ввод целей ---
        input_group = QGroupBox("Цели для проверки")
        input_layout = QVBoxLayout()

        self.input_edit = QLineEdit()
        self.input_edit.setPlaceholderText(
            "192.168.1.0/24   |   192.168.3.10 - 192.168.3.50   |   8.8.8.8"
        )
        self.input_edit.returnPressed.connect(self.start_check)
        input_layout.addWidget(self.input_edit)

        hint = QLabel(
            "Поддерживается: CIDR (192.168.1.0/24), диапазон "
            "(192.168.3.10 - 192.168.3.50), список через запятую "
            "или перенос строки."
        )
        hint.setObjectName("hintLabel")
        hint.setWordWrap(True)
        input_layout.addWidget(hint)

        input_group.setLayout(input_layout)
        root.addWidget(input_group)

        # --- опции ---
        options = QHBoxLayout()

        options.addWidget(QLabel("Таймаут:"))
        self.timeout_spin = QSpinBox()
        self.timeout_spin.setRange(PING_TIMEOUT_MIN, PING_TIMEOUT_MAX)
        self.timeout_spin.setValue(PING_DEFAULT_TIMEOUT)
        self.timeout_spin.setSuffix(" сек")
        options.addWidget(self.timeout_spin)

        options.addSpacing(OPTIONS_SPACING)

        options.addWidget(QLabel("Потоков:"))
        self.workers_spin = QSpinBox()
        self.workers_spin.setRange(PING_WORKERS_MIN, PING_WORKERS_MAX)
        self.workers_spin.setValue(PING_DEFAULT_WORKERS)
        options.addWidget(self.workers_spin)

        options.addSpacing(OPTIONS_SPACING)

        self.only_available_check = QCheckBox("Показывать только доступные")
        self.only_available_check.stateChanged.connect(self._on_filter_changed)
        options.addWidget(self.only_available_check)

        options.addStretch()
        root.addLayout(options)

        # --- кнопки ---
        buttons = QHBoxLayout()

        self.start_btn = QPushButton("▶  Начать проверку")
        self.start_btn.setObjectName("startBtn")
        self.start_btn.setMinimumHeight(BUTTON_MIN_HEIGHT)
        self.start_btn.clicked.connect(self.start_check)
        buttons.addWidget(self.start_btn)

        self.stop_btn = QPushButton("■  Остановить")
        self.stop_btn.setObjectName("stopBtn")
        self.stop_btn.setMinimumHeight(BUTTON_MIN_HEIGHT)
        self.stop_btn.clicked.connect(self.stop_check)
        self.stop_btn.setEnabled(False)
        buttons.addWidget(self.stop_btn)

        self.sort_btn = QPushButton("⇅  Сортировать")
        self.sort_btn.setMinimumHeight(BUTTON_MIN_HEIGHT)
        self.sort_btn.clicked.connect(self.sort_results)
        self.sort_btn.setEnabled(False)
        buttons.addWidget(self.sort_btn)

        self.save_btn = QPushButton("💾  Сохранить")
        self.save_btn.setMinimumHeight(BUTTON_MIN_HEIGHT)
        self.save_btn.clicked.connect(self.save_results)
        self.save_btn.setEnabled(False)
        buttons.addWidget(self.save_btn)

        self.clear_btn = QPushButton("Очистить")
        self.clear_btn.setMinimumHeight(BUTTON_MIN_HEIGHT)
        self.clear_btn.clicked.connect(self.clear_results)
        buttons.addWidget(self.clear_btn)

        root.addLayout(buttons)

        # --- обнаружение сетей ---
        discover_row = QHBoxLayout()
        self.discover_btn = QPushButton("🌐  Обнаружить сети")
        self.discover_btn.setMinimumHeight(BUTTON_MIN_HEIGHT)
        self.discover_btn.clicked.connect(self.discover_networks)
        discover_row.addWidget(self.discover_btn)
        discover_row.addStretch()
        root.addLayout(discover_row)

        # --- прогресс / статистика ---
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        root.addWidget(self.progress_bar)

        self.stats_label = QLabel("Готов к работе")
        root.addWidget(self.stats_label)

        # --- результаты ---
        self.result_view = ResultView()
        root.addWidget(self.result_view, 1)

        self.setLayout(root)

    # ---------------- масштабирование ----------------
    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._resize_timer.start(SCALE_DEBOUNCE_MS)

    def _apply_scale_from_window(self):
        base_w = max(1, WINDOW_WIDTH)
        base_h = max(1, WINDOW_HEIGHT)
        scale = min(self.width() / base_w, self.height() / base_h)
        scale = max(SCALE_MIN, min(SCALE_MAX, scale))
        if abs(scale - self._scale) < 0.01:
            return
        self._apply_scale(scale)

    def _apply_scale(self, scale):
        self._scale = scale

        app = QApplication.instance()
        if app is not None:
            app.setStyleSheet(build_stylesheet(scale))

        # кнопки
        for btn in (
            self.start_btn, self.stop_btn, self.sort_btn,
            self.save_btn, self.clear_btn, self.discover_btn,
        ):
            btn.setMinimumHeight(round(BUTTON_MIN_HEIGHT * scale))

        # минимальный размер окна
        self.setMinimumSize(
            round(WINDOW_MIN_W * scale),
            round(WINDOW_MIN_H * scale),
        )

        # отступы/промежутки у layout’ов
        root = self.layout()
        if root is not None:
            root.setSpacing(round(LAYOUT_SPACING * scale))
            root.setContentsMargins(
                round(LAYOUT_MARGIN * scale),
                round(LAYOUT_MARGIN * scale),
                round(LAYOUT_MARGIN * scale),
                round(LAYOUT_MARGIN * scale),
            )

    # ---------------- действия ----------------
    def clear_results(self):
        self.result_view.clear_results()
        self.results = []
        self.stats_label.setText("Готов к работе")
        self.save_btn.setEnabled(False)
        self.sort_btn.setEnabled(False)

    def discover_networks(self):
        local_nets = discover_local_networks()
        routed_nets = discover_routed_networks(local_nets)

        if not local_nets and not routed_nets:
            QMessageBox.information(
                self, "Обнаружение сетей",
                "Активных IPv4-интерфейсов и маршрутов не найдено."
            )
            return

        self.result_view.render_networks(local_nets, routed_nets)
        self.stats_label.setText(
            f"Локальных сетей: {len(local_nets)}, "
            f"маршрутизируемых: {len(routed_nets)}"
        )

    def start_check(self):
        if self.worker and self.worker.isRunning():
            return

        try:
            targets = parse_targets(self.input_edit.text())
        except ValueError as e:
            QMessageBox.warning(self, "Ошибка ввода", str(e))
            return

        if len(targets) > CONFIRM_THRESHOLD:
            reply = QMessageBox.question(
                self, "Подтверждение",
                f"Будет проверено {len(targets)} адресов. Продолжить?",
                QMessageBox.Yes | QMessageBox.No, QMessageBox.Yes
            )
            if reply != QMessageBox.Yes:
                return

        self.result_view.clear_results()
        self.results = []

        self.progress_bar.setVisible(True)
        self.progress_bar.setRange(0, len(targets))
        self.progress_bar.setValue(0)

        self._set_running_state(True)
        self.stats_label.setText(f"Проверка… 0 / {len(targets)}")

        self.worker = PingWorker(
            targets,
            timeout=self.timeout_spin.value(),
            max_workers=self.workers_spin.value(),
        )
        self.worker.result_ready.connect(self.on_result)
        self.worker.progress.connect(self.on_progress)
        self.worker.all_finished.connect(self.on_finished)
        self.worker.start()

    def stop_check(self):
        if self.worker and self.worker.isRunning():
            self.worker.stop()
            self.stats_label.setText("Остановка…")

    def sort_results(self):
        if not self.results:
            return

        def key(item):
            ip = ipaddress.ip_address(item[0])
            return (ip.version, int(ip))

        self.results.sort(key=key)
        self._rerender_all()

    def save_results(self):
        text = self.result_view.toPlainText().strip()
        if not text:
            return
        path, _ = QFileDialog.getSaveFileName(
            self, "Сохранить результаты", "ping_results.txt",
            "Text files (*.txt);;All files (*)"
        )
        if path:
            try:
                with open(path, 'w', encoding='utf-8-sig') as f:
                    f.write(text + "\n")
                QMessageBox.information(
                    self, "Сохранено",
                    f"Результаты сохранены:\n{path}"
                )
            except OSError as e:
                QMessageBox.critical(
                    self, "Ошибка",
                    f"Не удалось сохранить:\n{e}"
                )

    # ---------------- колбэки воркера ----------------
    def on_result(self, ip, ok, rc, mac):
        self.results.append((ip, ok, rc, mac))
        if ok or not self.only_available_check.isChecked():
            self.result_view.render_one(ip, ok, rc, mac)

    def on_progress(self, done, total):
        self.progress_bar.setValue(done)
        self.stats_label.setText(f"Проверка… {done} / {total}")

    def on_finished(self, available, done):
        self.progress_bar.setVisible(False)
        self._set_running_state(False)
        self.save_btn.setEnabled(bool(self.results))
        self.sort_btn.setEnabled(bool(self.results))

        prefix = "Остановлено" if (self.worker and self.worker.stopped) else "Готово"
        self.stats_label.setText(f"{prefix}: доступно {available} из {done}")

        self._rerender_all()

    # ---------------- помощники ----------------
    def _rerender_all(self):
        self.result_view.render_all(
            self.results,
            only_available=self.only_available_check.isChecked(),
        )

    def _on_filter_changed(self, _state=None):
        if self.worker and self.worker.isRunning():
            return
        if not self.results:
            return
        self._rerender_all()

    def _set_running_state(self, running):
        self.start_btn.setEnabled(not running)
        self.stop_btn.setEnabled(running)
        self.clear_btn.setEnabled(not running)
        self.input_edit.setEnabled(not running)
        self.timeout_spin.setEnabled(not running)
        self.workers_spin.setEnabled(not running)
        self.only_available_check.setEnabled(not running)
        self.discover_btn.setEnabled(not running)
        if running:
            self.save_btn.setEnabled(False)
            self.sort_btn.setEnabled(False)

    def closeEvent(self, event):
        if self.worker and self.worker.isRunning():
            self.worker.stop()
            wait_ms = (self.timeout_spin.value() + CLOSE_EXTRA_WAIT) * 1000
            if not self.worker.wait(wait_ms):
                self.worker.terminate()
                self.worker.wait(CLOSE_TERMINATE_WAIT)
        event.accept()