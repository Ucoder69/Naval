from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QIntValidator
from PyQt6.QtWidgets import (
    QHBoxLayout, QLabel, QLineEdit, QListWidget, QListWidgetItem,
    QPushButton, QVBoxLayout, QWidget,
)


class HostsPage(QWidget):
    back_clicked = pyqtSignal()
    host_selected = pyqtSignal(str, int)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("hostsPage")
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self._items = {}

        layout = QVBoxLayout(self)
        layout.setContentsMargins(50, 40, 50, 40)
        layout.setSpacing(20)

        header = QHBoxLayout()
        title = QLabel("Naval")
        title.setObjectName("smallTitle")
        back_btn = QPushButton("✕")
        back_btn.setObjectName("settingsButton")
        back_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        back_btn.clicked.connect(lambda: self.back_clicked.emit())
        header.addWidget(title)
        header.addStretch()
        header.addWidget(back_btn)
        layout.addLayout(header)

        self.status_label = QLabel()
        self.status_label.setObjectName("metaLabel")
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.status_label)

        self.host_list = QListWidget()
        self.host_list.setObjectName("hostList")
        self.host_list.itemClicked.connect(
            lambda item: self.host_selected.emit(*item.data(Qt.ItemDataRole.UserRole))
        )
        layout.addWidget(self.host_list, stretch=1)

        # Manual connect, for networks that block discovery
        manual = QHBoxLayout()
        self.ip_input = QLineEdit()
        self.ip_input.setObjectName("dialogInput")
        self.ip_input.setPlaceholderText("IP address")
        self.port_input = QLineEdit("5000")
        self.port_input.setObjectName("dialogInput")
        self.port_input.setValidator(QIntValidator(1, 65535, self))
        self.port_input.setFixedWidth(160)
        connect_btn = QPushButton("Connect")
        connect_btn.setProperty("class", "dialogButton")
        connect_btn.clicked.connect(self._connect_manual)
        self.ip_input.returnPressed.connect(self._connect_manual)
        manual.addWidget(self.ip_input)
        manual.addWidget(self.port_input)
        manual.addWidget(connect_btn)
        layout.addLayout(manual)

    def _connect_manual(self):
        ip, port = self.ip_input.text().strip(), self.port_input.text()
        if ip and port.isdigit() and 0 < int(port) <= 65535:
            self.host_selected.emit(ip, int(port))

    def show_searching(self):
        self.host_list.clear()
        self._items.clear()
        self.status_label.setText("Searching for hosts...")

    def update_host(self, user, address):
        """address is (ip, port), or None when the host disappears."""
        item = self._items.pop(user, None)
        if item:
            self.host_list.takeItem(self.host_list.row(item))
        if address:
            item = QListWidgetItem(f"{user}   {address[0]}:{address[1]}")
            item.setData(Qt.ItemDataRole.UserRole, address)
            self.host_list.addItem(item)
            self._items[user] = item
        self.status_label.setText("Select a host" if self._items else "Searching for hosts...")
