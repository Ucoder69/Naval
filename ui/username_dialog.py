from PyQt6.QtCore import QRegularExpression, Qt
from PyQt6.QtGui import QRegularExpressionValidator
from PyQt6.QtWidgets import (
    QDialog, QHBoxLayout, QLabel, QLineEdit, QPushButton, QVBoxLayout,
)


class UsernameDialog(QDialog):
    def __init__(self, parent=None, current=""):
        super().__init__(parent)
        self.setWindowTitle("Enter Username")
        self.setFixedSize(700, 350)
        self.setModal(True)
        self.username = None

        layout = QVBoxLayout(self)
        layout.setContentsMargins(40, 40, 40, 40)
        layout.setSpacing(25)

        name_label = QLabel("Name:")
        name_label.setObjectName("dialogTitleLabel")
        layout.addWidget(name_label)

        self.name_input = QLineEdit()
        self.name_input.setObjectName("dialogInput")
        self.name_input.setPlaceholderText("Enter your handle...")
        # dots break mDNS service names
        self.name_input.setMaxLength(30)
        self.name_input.setValidator(
            QRegularExpressionValidator(QRegularExpression(r"[^.:]+"), self)
        )
        self.name_input.setText(current or "")
        layout.addWidget(self.name_input)

        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(30)
        btn_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.cancel_btn = QPushButton("Cancel")
        self.cancel_btn.setProperty("class", "dialogButton")
        self.cancel_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.cancel_btn.clicked.connect(self.reject)

        self.accept_btn = QPushButton("Accept")
        self.accept_btn.setProperty("class", "dialogButton")
        self.accept_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.accept_btn.clicked.connect(self.on_accept)

        btn_layout.addWidget(self.cancel_btn)
        btn_layout.addWidget(self.accept_btn)
        layout.addLayout(btn_layout)

    def on_accept(self):
        text = self.name_input.text().strip()
        if text:
            self.username = text
            self.accept()
