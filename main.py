#!/usr/bin/env python3
import sys
from gui import PingApp
from PyQt5.QtCore import Qt
from styles import build_stylesheet
from PyQt5.QtWidgets import QApplication


def main():
    QApplication.setAttribute(Qt.AA_EnableHighDpiScaling, True)
    QApplication.setAttribute(Qt.AA_UseHighDpiPixmaps, True)

    app = QApplication(sys.argv)
    app.setStyle('Fusion')
    app.setStyleSheet(build_stylesheet())

    window = PingApp()
    window.show()
    sys.exit(app.exec_())


if __name__ == '__main__':
    main()

