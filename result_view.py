"""Отображение результатов: рендер строк, дубли, блок конфликтов."""

from collections import Counter
from PyQt5.QtWidgets import QPlainTextEdit
from PyQt5.QtGui import QTextCharFormat, QColor, QTextCursor
from settings import (COLOR_RESULT_OK, COLOR_RESULT_FAIL, COLOR_RESULT_DUP, COLOR_RESULT_FG)


class ResultView(QPlainTextEdit):
    """Поле результатов с поддержкой цветного рендера и подсветки дублей."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("resultText")
        self.setReadOnly(True)

    # ---------------- публичные ----------------
    def clear_results(self):
        self.clear()

    def render_all(self, results, only_available=False):
        """Полная перерисовка: блок конфликтов + основной список."""
        if not results:
            self.clear()
            return

        dup_ips, dup_macs = self._duplicate_sets(results)
        self.clear()

        if dup_ips or dup_macs:
            self._render_conflicts_block(results, dup_ips, dup_macs)

        for ip, ok, rc, mac in results:
            if only_available and not ok:
                continue
            self._render_result(
                ip, ok, rc, mac,
                dup_ip=ip in dup_ips,
                dup_mac=bool(mac) and mac in dup_macs,
            )

    def render_one(self, ip, ok, rc, mac):
        """Одиночный рендер во время сканирования (без пометок дублей)."""
        self._render_result(ip, ok, rc, mac, dup_ip=False, dup_mac=False)

    def render_networks(self, local_nets, routed_nets):
        """Выводит список обнаруженных подсетей: сначала локальные,
        потом маршрутизируемые.
        """
        self.clear()

        # --- локальные ---
        header_fmt = QTextCharFormat()
        header_fmt.setForeground(QColor(COLOR_RESULT_OK))
        cursor = self.textCursor()
        cursor.movePosition(QTextCursor.End)
        cursor.insertText("=== Локальные сети ===\n", header_fmt)

        fmt = QTextCharFormat()
        fmt.setForeground(QColor(COLOR_RESULT_FG))
        for net in local_nets:
            cursor = self.textCursor()
            cursor.movePosition(QTextCursor.End)
            cursor.insertText(f"{net}\n", fmt)

        # --- маршрутизируемые ---
        if routed_nets:
            cursor = self.textCursor()
            cursor.movePosition(QTextCursor.End)
            cursor.insertText("\n=== Маршрутизируемые сети ===\n", header_fmt)
            for net in routed_nets:
                cursor = self.textCursor()
                cursor.movePosition(QTextCursor.End)
                cursor.insertText(f"{net}\n", fmt)

    # ---------------- внутреннее ----------------
    @staticmethod
    def _duplicate_sets(results):
        ip_counter = Counter()
        mac_counter = Counter()
        for ip, _ok, _rc, mac in results:
            ip_counter[ip] += 1
            if mac:
                mac_counter[mac] += 1
        dup_ips = {ip for ip, cnt in ip_counter.items() if cnt > 1}
        dup_macs = {mac for mac, cnt in mac_counter.items() if cnt > 1}
        return dup_ips, dup_macs

    def _render_conflicts_block(self, results, dup_ips, dup_macs):
        header_fmt = QTextCharFormat()
        header_fmt.setForeground(QColor(COLOR_RESULT_DUP))
        cursor = self.textCursor()
        cursor.movePosition(QTextCursor.End)
        cursor.insertText("=== Конфликты (дубли IP / MAC) ===\n", header_fmt)

        for ip, ok, rc, mac in results:
            is_dup_ip = ip in dup_ips
            is_dup_mac = bool(mac) and mac in dup_macs
            if not (is_dup_ip or is_dup_mac):
                continue
            self._render_result(
                ip, ok, rc, mac,
                dup_ip=is_dup_ip,
                dup_mac=is_dup_mac,
            )

        sep_fmt = QTextCharFormat()
        sep_fmt.setForeground(QColor(COLOR_RESULT_FG))
        cursor = self.textCursor()
        cursor.movePosition(QTextCursor.End)
        cursor.insertText("\n=== Все результаты ===\n", sep_fmt)

    def _render_result(self, ip, ok, rc, mac="", dup_ip=False, dup_mac=False):
        fmt = QTextCharFormat()

        if dup_ip or dup_mac:
            fmt.setForeground(QColor(COLOR_RESULT_DUP))
            marks = []
            if dup_ip:
                marks.append("дубль IP")
            if dup_mac:
                marks.append("дубль MAC")
            suffix = f"  [{mac}]" if mac else ""
            line = f"!  {ip}{suffix}  ({', '.join(marks)})\n"
        elif ok:
            fmt.setForeground(QColor(COLOR_RESULT_OK))
            suffix = f"  [{mac}]" if mac else ""
            line = f"✓  {ip}{suffix}\n"
        else:
            fmt.setForeground(QColor(COLOR_RESULT_FAIL))
            if rc == -2:
                line = f"✗  {ip}  (таймаут)\n"
            elif rc == -1:
                line = f"✗  {ip}  (ошибка запуска)\n"
            else:
                line = f"✗  {ip}  (недоступен, rc={rc})\n"

        cursor = self.textCursor()
        cursor.movePosition(QTextCursor.End)
        cursor.insertText(line, fmt)

        sb = self.verticalScrollBar()
        sb.setValue(sb.maximum())