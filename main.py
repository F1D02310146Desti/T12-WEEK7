import sys
from PySide6.QtWidgets import QApplication
from PySide6.QtCore import Qt
from dashboard_window import DashboardWindow


if __name__ == "__main__":
    
    QApplication.setHighDpiScaleFactorRoundingPolicy(
        Qt.HighDpiScaleFactorRoundingPolicy.PassThrough
    )

    app = QApplication(sys.argv)
    app.setApplicationName("Supermarket Sales Dashboard")

    window = DashboardWindow()
    window.show()

    sys.exit(app.exec())
