import sys

from PyQt6.QtWidgets import QApplication

import backend.encryption as en
from ui.main_window import MainNavalApp

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainNavalApp()
    window.show()
    code = app.exec()
    en.shutdown_pool()
    sys.exit(code)
