from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtWidgets import QHBoxLayout, QLabel, QPushButton, QVBoxLayout, QWidget


class LandingPage(QWidget):
    host_clicked = pyqtSignal()
    join_clicked = pyqtSignal()
    settings_clicked = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("landingPage")
        # Needed so a QWidget subclass paints its stylesheet background
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(50, 40, 50, 40)

        # Top Header Bar
        header_layout = QHBoxLayout()
        version_label = QLabel("v0.9")
        version_label.setObjectName("metaLabel")

        settings_btn = QPushButton("⚙")
        settings_btn.setObjectName("settingsButton")
        settings_btn.setCursor(Qt.CursorShape.PointingHandCursor)

        settings_btn.clicked.connect(lambda: self.settings_clicked.emit())

        header_layout.addWidget(version_label)
        header_layout.addStretch()
        header_layout.addWidget(settings_btn)
        layout.addLayout(header_layout)

        # Center Content Area
        layout.addStretch(1)

        title_label = QLabel("Naval")
        title_label.setObjectName("titleLabel")
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title_label)

        layout.addSpacing(30)

        # Buttons Row (HOST & JOIN)
        buttons_layout = QHBoxLayout()
        buttons_layout.setSpacing(40)
        buttons_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        host_btn = QPushButton("HOST ↗")
        host_btn.setProperty("class", "actionButton")
        host_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        host_btn.clicked.connect(lambda: self.host_clicked.emit())

        join_btn = QPushButton("JOIN 📶")
        join_btn.setProperty("class", "actionButton")
        join_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        join_btn.clicked.connect(lambda: self.join_clicked.emit())

        buttons_layout.addWidget(host_btn)
        buttons_layout.addWidget(join_btn)
        layout.addLayout(buttons_layout)

        layout.addStretch(1)

        # Footer
        footer_label = QLabel("©2026 Ucoder69")
        footer_label.setObjectName("metaLabel")
        footer_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(footer_label)
