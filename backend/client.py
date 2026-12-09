import socket
import threading
import time
from typing import Callable
from zeroconf import ServiceBrowser, ServiceListener, Zeroconf

from backend.app import run_chat
from backend.config import get_username
from backend.server import NavalServer  # Reuses your offline & virtual-NIC-safe get_local_ip()


class _NavalListener(ServiceListener):
    def __init__(
        self,
        peers: dict[str, tuple[str, int]],
        lock: threading.Lock,
        on_peer_change: Callable[[str, tuple[str, int] | None], None] | None = None,
    ):
        self._peers = peers
        self._lock = lock
        self._on_peer_change = on_peer_change
        self._service_to_user: dict[str, str] = {}

    def add_service(self, zc: Zeroconf, service_type: str, name: str) -> None:
        info = zc.get_service_info(service_type, name)
        if not info or not info.addresses:
            return

        ip = socket.inet_ntoa(info.addresses[0])
        port = info.port
        user = info.properties.get(b"user", b"").decode("utf-8", errors="replace")
        if not user:
            return

        with self._lock:
            self._peers[user] = (ip, port)
            self._service_to_user[name] = user

        if self._on_peer_change:
            self._on_peer_change(user, (ip, port))
        else:
            print(f"Found {user} @ {ip}:{port}")

    def remove_service(self, zc: Zeroconf, service_type: str, name: str) -> None:
        with self._lock:
            user = self._service_to_user.pop(name, None)
            if user:
                self._peers.pop(user, None)

        if user and self._on_peer_change:
            self._on_peer_change(user, None)

    def update_service(self, zc: Zeroconf, service_type: str, name: str) -> None:
        self.add_service(zc, service_type, name)


class NavalClient:
    SERVICE_TYPE = "_naval._tcp.local."
    BUFFER_SIZE = 16 * 1024 * 1024

    def __init__(
        self,
        username: str,
        on_peer_change: Callable[[str, tuple[str, int] | None], None] | None = None,
    ):
        self.username = username
        self.on_peer_change = on_peer_change

        self.peers: dict[str, tuple[str, int]] = {}
        self._lock = threading.Lock()
        self.zeroconf: Zeroconf | None = None
        self.browser: ServiceBrowser | None = None
        self.sock: socket.socket | None = None

    def start_discovery(self) -> None:
        if self.zeroconf is not None:
            return
        local_ip = NavalServer.get_local_ip()
        self.zeroconf = Zeroconf(interfaces=[local_ip])
        listener = _NavalListener(self.peers, self._lock, self.on_peer_change)
        self.browser = ServiceBrowser(self.zeroconf, self.SERVICE_TYPE, listener)

    def stop_discovery(self) -> None:
        if self.zeroconf:
            self.zeroconf.close()
            self.zeroconf = None
            self.browser = None

    def get_peers(self) -> dict[str, tuple[str, int]]:
        with self._lock:
            return dict(self.peers)

    def _create_socket(self) -> socket.socket:
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
        s.setsockopt(socket.SOL_SOCKET, socket.SO_SNDBUF, self.BUFFER_SIZE)
        s.setsockopt(socket.SOL_SOCKET, socket.SO_RCVBUF, self.BUFFER_SIZE)
        return s

    def connect(self, ip: str, port: int) -> None:
        self.stop_discovery()
        try:
            self.sock = self._create_socket()
            self.sock.connect((ip, port))
            run_chat(self.sock, self.username)
        finally:
            self.close()

    def close(self) -> None:
        self.stop_discovery()
        if self.sock:
            try:
                self.sock.close()
            except OSError:
                pass
            self.sock = None

    def run(self) -> None:
        try:
            self.start_discovery()
            print("Searching for servers...")
            time.sleep(2)

            choice = input("Connect to (username) or press Enter for manual:\n").strip()
            discovered = self.get_peers()

            if choice and choice in discovered:
                ip, port = discovered[choice]
            else:
                ip = input(f"IP [{NavalServer.get_local_ip()}]: ").strip() or NavalServer.get_local_ip()
                port = int(input("PORT: ").strip())

            self.connect(ip, port)
        finally:
            self.close()


if __name__ == "__main__":
    user = get_username()
    cli = NavalClient(username=user)
    cli.run()
