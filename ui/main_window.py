import os
import threading
from pathlib import Path

from PyQt6.QtCore import pyqtSignal
from PyQt6.QtGui import QFontDatabase
from PyQt6.QtWidgets import QDialog, QMainWindow, QStackedWidget

import backend.app as app
from backend.client import NavalClient
from backend.config import get_username, set_mode, set_username
from ui.chat_page import ChatPage
from ui.hosts_page import HostsPage
from ui.landing_page import LandingPage
from ui.session import ChatSession
from ui.styles import STYLE_SHEET
from ui.username_dialog import UsernameDialog

FONT_PATH = str(Path(__file__).resolve().parent.parent / "Righteous-Regular.ttf")


class MainNavalApp(QMainWindow):
    """The single application window. Pages are swapped inside it."""

    # From the discovery threads back to the UI thread
    peer_changed = pyqtSignal(object, str, object)
    discovery_failed = pyqtSignal(object, str)

    def __init__(self):
        super().__init__()
        self.setWindowTitle("NAVAL")
        self.resize(1920, 1080)
        QFontDatabase.addApplicationFont(FONT_PATH)

        self.session = None
        self.client = None  # discovery, only while the hosts page is open

        self.stacked_widget = QStackedWidget()
        self.setCentralWidget(self.stacked_widget)
        self.page_landing = LandingPage()
        self.page_hosts = HostsPage()
        self.page_chat = ChatPage()
        for page in (self.page_landing, self.page_hosts, self.page_chat):
            self.stacked_widget.addWidget(page)

        self.page_landing.host_clicked.connect(self.host)
        self.page_landing.join_clicked.connect(self.browse)
        self.page_landing.settings_clicked.connect(self.change_username)
        self.page_hosts.back_clicked.connect(self.show_landing)
        self.page_hosts.host_selected.connect(self.join)
        self.page_chat.back_clicked.connect(self.show_landing)
        self.page_chat.text_entered.connect(self.send_text)
        self.page_chat.file_chosen.connect(self.send_file)
        self.page_chat.mode_chosen.connect(self.set_transfer_mode)
        self.peer_changed.connect(self.on_peer_changed)
        self.discovery_failed.connect(self.on_discovery_failed)

        self.setStyleSheet(STYLE_SHEET)

    # ---------- username ----------
    def change_username(self):
        dialog = UsernameDialog(self, get_username())
        if dialog.exec() == QDialog.DialogCode.Accepted and dialog.username:
            set_username(dialog.username)

    def require_username(self):
        if not get_username():
            self.change_username()
        return get_username()

    # ---------- navigation ----------
    def host(self):
        username = self.require_username()
        if not username:
            return
        self.page_chat.reset("Starting server...")
        self.stacked_widget.setCurrentWidget(self.page_chat)
        self.start_session(username).host()

    def browse(self):
        username = self.require_username()
        if not username:
            return
        self.page_hosts.show_searching()
        self.stacked_widget.setCurrentWidget(self.page_hosts)

        client = NavalClient(username)
        client.on_peer_change = lambda user, addr: self.peer_changed.emit(client, user, addr)
        self.client = client

        def start():
            try:
                client.start_discovery()
                if self.client is not client:  # user already left
                    client.stop_discovery()
            except Exception as error:
                self.discovery_failed.emit(client, str(error))

        threading.Thread(target=start, daemon=True).start()

    def join(self, ip, port):
        self.stop_discovery()
        self.page_chat.reset("Connecting...")
        self.stacked_widget.setCurrentWidget(self.page_chat)
        self.start_session(get_username()).join(ip, port)

    def show_landing(self):
        self.stop_discovery()
        self.end_session()
        self.stacked_widget.setCurrentWidget(self.page_landing)

    # ---------- discovery ----------
    def stop_discovery(self):
        client, self.client = self.client, None
        if client:  # closing zeroconf is slow, so do it off the UI thread
            threading.Thread(target=client.stop_discovery, daemon=True).start()

    def on_peer_changed(self, client, user, address):
        if client is self.client:
            self.page_hosts.update_host(user, address)

    def on_discovery_failed(self, client, message):
        if client is self.client:
            self.page_hosts.status_label.setText(f"Search failed: {message}")

    # ---------- session ----------
    def start_session(self, username):
        self.end_session()
        session = ChatSession(username)
        session.event.connect(lambda kind, value: self.on_event(session, kind, value))
        self.session = session
        return session

    def end_session(self):
        session, self.session = self.session, None
        return session.close() if session else None

    def on_event(self, session, kind, value):
        if session is not self.session:
            return  # late event from a chat we already left
        chat = self.page_chat
        if kind == "listening":
            chat.status_label.setText(f"Waiting for connection on {value[0]}:{value[1]}")
        elif kind == "secure":
            chat.set_connected(True)
            chat.status_label.setText(f"Secure | Safety code {value}")
            chat.add_info("Compare the safety code with your peer before sharing anything.")
        elif kind == "peer":
            chat.add_info(f"{value} joined")
        elif kind == "message":
            chat.add_message(session.peer_name, value)
        elif kind == "info":
            chat.mode_box.setCurrentText(app.TUNER.mode)
            chat.add_info(value)
        elif kind == "progress":
            chat.show_progress(value)
        elif kind == "sent":
            chat.show_progress(None)
            chat.attach_btn.setEnabled(chat.msg_input.isEnabled())
        elif kind == "error":
            chat.add_info(f"Connection error: {value}")
        elif kind == "closed":
            chat.set_connected(False)
            chat.status_label.setText("Disconnected")

    def send_text(self, text):
        if text.startswith("/") and self.run_command(text):
            return
        if self.session and self.session.key:
            self.session.send_text(text)
            self.page_chat.add_message("You", text)

    def run_command(self, text):
        """The chat commands from the README. Returns False if not a command."""
        command, _, argument = text.partition(" ")
        argument = argument.strip()
        if command == "/quit":
            self.show_landing()
        elif command == "/send":
            path = os.path.expanduser(argument)
            if os.path.isfile(path):
                self.send_file(path)
            else:
                self.page_chat.add_info("File not found")
        elif command == "/mode":
            if argument in ("", "status"):
                self.page_chat.add_info(self.transfer_status())
            else:
                self.set_transfer_mode(argument.lower())
        else:
            return False
        return True

    def transfer_status(self):
        # Not TUNER.status(): it fails when no ping has been measured
        t = app.TUNER
        ping = f"{t.ping}ms" if t.ping != "" else "unknown"
        return (f"Mode: {t.mode.capitalize()} | Chunk: {t.chunk_size // 1024 // 1024}MB | "
                f"Queue: {t.queue_size} | Ping: {ping}")

    def send_file(self, path):
        if not (self.session and self.session.key):
            return
        if self.session.send_file(path):
            self.page_chat.attach_btn.setEnabled(False)
        else:
            self.page_chat.add_info("Wait for the current file to finish")

    def set_transfer_mode(self, mode):
        ok, message = app.TUNER.apply_mode(mode)
        if ok:
            set_mode(mode.title())
        self.page_chat.mode_box.setCurrentText(app.TUNER.mode)
        self.page_chat.add_info(message)

    def closeEvent(self, event):
        client, self.client = self.client, None
        if client:
            client.stop_discovery()
        closer = self.end_session()
        if closer:
            closer.join(timeout=2)
        super().closeEvent(event)
