import socket
from zeroconf import ServiceInfo, Zeroconf
from backend.app import run_chat
from backend.config import get_username
import struct
import os

class NavalServer:
    SERVICE_TYPE = "_naval._tcp.local."
    DEFAULT_PORTS = (5000, 5001)
    BUFFER_SIZE = 16 * 1024 * 1024
    VIRTUAL_PREFIXES = ("docker", "br-", "veth", "virbr", "vmnet", "vboxnet", "wsl", "tun", "tap", "tailscale")
    
    def __init__(self, username: str, ports: tuple[int, ...] = DEFAULT_PORTS, version: str = "1.0"):
        self.username = username
        self.ports = ports
        self.version = version

        self.ip: str | None = None
        self.port: int | None = None
        self.sock: socket.socket | None = None
        self.conn: socket.socket | None = None
        self.zeroconf: Zeroconf | None = None
        self.service_info: ServiceInfo | None = None
        
    @classmethod
    def get_local_ip(cls) -> str:
    # 1. On Linux, inspect real network interfaces directly and skip virtual adapters
        if os.name == "posix" and os.path.exists("/sys/class/net"):
            import fcntl
            candidates: list[tuple[int, str]] = []

            for iface in os.listdir("/sys/class/net"):
                if iface == "lo" or iface.startswith(cls.VIRTUAL_PREFIXES):
                    continue

                # Skip interfaces that are powered down / disconnected
                try:
                    with open(f"/sys/class/net/{iface}/operstate") as f:
                        if f.read().strip() != "up":
                            continue
                except OSError:
                    continue

                # Query the interface's IPv4 address via ioctl (SIOCGIFADDR = 0x8915)
                try:
                    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
                        packed = fcntl.ioctl(
                            s.fileno(),
                            0x8915,
                            struct.pack("256s", iface[:15].encode("utf-8")),
                        )
                        ip = socket.inet_ntoa(packed[20:24])
                        # Prioritize typical home/office LAN subnets (192.168.x.x, 10.x.x.x)
                        priority = 0 if ip.startswith(("192.168.", "10.")) else 1
                        candidates.append((priority, ip))
                except OSError:
                    continue

            if candidates:
                candidates.sort(key=lambda item: item[0])
                return candidates[0][1]

        # 2. Cross-platform fallback 
        for target in ("10.255.255.255", "192.168.255.255", "8.8.8.8"):
            try:
                with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
                    s.connect((target, 1))
                    ip = s.getsockname()[0]
                    if not ip.startswith(("127.", "172.17.", "169.254.")):
                        return ip
            except OSError:
                continue

        return "127.0.0.1"
    
    def _bind_port(self, ip: str) -> tuple[socket.socket, int]:
        for port in self.ports:
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            s.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
            s.setsockopt(socket.SOL_SOCKET, socket.SO_SNDBUF, self.BUFFER_SIZE)
            s.setsockopt(socket.SOL_SOCKET, socket.SO_RCVBUF, self.BUFFER_SIZE)
            try:
                s.bind((ip, port))
                return s, port
            except OSError:
                s.close()
        raise RuntimeError(f"No available ports in {self.ports}!")

    def _start_mdns(self) -> None:
        self.zeroconf = Zeroconf(interfaces=[self.ip])
        service_name = f"{self.username}.{self.SERVICE_TYPE}"
        self.service_info = ServiceInfo(
            self.SERVICE_TYPE,
            service_name,
            addresses=[socket.inet_aton(self.ip)],
            port=self.port,
            properties={
                b"user": self.username.encode(),
                b"ver": self.version.encode(),
            },
        )
        self.zeroconf.register_service(self.service_info)

    def start(self) -> None:
        try:
            self.ip = self.get_local_ip()
            self.sock, self.port = self._bind_port(self.ip)
            self.sock.listen(1)
            print(f"Listening on {self.ip}:{self.port}...")

            self._start_mdns()

            self.conn, addr = self.sock.accept()
            print(f"Connected from {addr}")
            run_chat(self.conn, self.username)
        finally:
            self.stop()

    def stop(self) -> None:
        if self.zeroconf and self.service_info:
            try:
                self.zeroconf.unregister_service(self.service_info)
            except Exception:
                pass
            self.zeroconf.close()
            self.zeroconf = None

        for sock in (self.conn, self.sock):
            if sock:
                try:
                    sock.close()
                except OSError:
                    pass
        self.conn = None
        self.sock = None


if __name__ == "__main__":
    user = "hi"
    srv = NavalServer(username=user)
    srv.start()
