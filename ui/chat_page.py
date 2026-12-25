import html

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtWidgets import (
    QComboBox, QFileDialog, QHBoxLayout, QLabel, QLineEdit, QProgressBar,
    QPushButton, QTextEdit, QVBoxLayout, QWidget,
)


class ChatPage(QWidget):
    back_clicked = pyqtSignal()
    text_entered = pyqtSignal(str)
    file_chosen = pyqtSignal(str)
    mode_chosen = pyqtSignal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("chatPage")
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(50, 40, 50, 40)
        layout.setSpacing(20)

        header = QHBoxLayout()
        title = QLabel("Naval")
        title.setObjectName("smallTitle")
        self.status_label = QLabel()
        self.status_label.setObjectName("metaLabel")
        self.mode_box = QComboBox()
        self.mode_box.setObjectName("modeBox")
        self.mode_box.addItems(["balanced", "normal", "turbo", "turbo+"])
        self.mode_box.textActivated.connect(self.mode_chosen.emit)
        back_btn = QPushButton("✕")
        back_btn.setObjectName("settingsButton")
        back_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        back_btn.clicked.connect(lambda: self.back_clicked.emit())
        header.addWidget(title)
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        header.addWidget(self.status_label, stretch=1)
        header.addWidget(self.mode_box)
        header.addWidget(back_btn)
        layout.addLayout(header)

        self.chat_display = QTextEdit()
        self.chat_display.setObjectName("chatDisplay")
        self.chat_display.setReadOnly(True)
        layout.addWidget(self.chat_display, stretch=1)

        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 1000)
        layout.addWidget(self.progress_bar)

        container = QWidget()
        container.setObjectName("chatInputContainer")
        row = QHBoxLayout(container)
        row.setContentsMargins(12, 10, 12, 10)
        self.attach_btn = QPushButton("+")
        self.msg_input = QLineEdit()
        self.msg_input.setObjectName("messageInput")
        self.msg_input.setPlaceholderText("Type a message...")
        self.send_btn = QPushButton("➔")
        for button in (self.attach_btn, self.send_btn):
            button.setObjectName("circleBtn")
            button.setCursor(Qt.CursorShape.PointingHandCursor)
        row.addWidget(self.attach_btn)
        row.addWidget(self.msg_input)
        row.addWidget(self.send_btn)
        layout.addWidget(container)

        self.attach_btn.clicked.connect(self._pick_file)
        self.send_btn.clicked.connect(self._submit)
        self.msg_input.returnPressed.connect(self._submit)

    def _submit(self):
        text = self.msg_input.text().strip()
        if text:
            self.msg_input.clear()
            self.text_entered.emit(text)

    def _pick_file(self):
        path, _ = QFileDialog.getOpenFileName(self, "Send a file")
        if path:
            self.file_chosen.emit(path)

    def reset(self, status):
        self.chat_display.clear()
        self.msg_input.clear()
        self.status_label.setText(status)
        self.show_progress(None)
        self.set_connected(False)

    def set_connected(self, connected):
        for widget in (self.attach_btn, self.msg_input, self.send_btn, self.mode_box):
            widget.setEnabled(connected)
        if not connected:
            self.show_progress(None)

    def add_message(self, name, text):
        # escape: peer text must never be treated as HTML
        self.chat_display.append(f"<b>{html.escape(name)}:</b> {html.escape(text)}")

    def add_info(self, text):
        self.chat_display.append(f"<i style='color:#a5b4fc'>{html.escape(text)}</i>")

    def show_progress(self, value):
        """value is (label, done_bytes, total_bytes) or None to hide."""
        self.progress_bar.setVisible(value is not None)
        if value:
            label, done, total = value
            mb = 1024 * 1024
            self.progress_bar.setValue(int(done * 1000 / total) if total else 1000)
            self.progress_bar.setFormat(f"{label} {done / mb:.1f} / {total / mb:.1f} MB")
