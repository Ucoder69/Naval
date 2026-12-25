"""Glue between the Qt UI and backend/. Never touches widgets; only emits signals."""
import hashlib
import os
import queue
import socket
import threading
import time
from collections import deque

from PyQt6.QtCore import QObject, pyqtSignal

import backend.app as app
import backend.encryption as en
import backend.protocol as protocol
import backend.transport as transport
from backend.client import NavalClient
from backend.server import NavalServer

RECEIVE_DIR = "received_files"
MAX_FRAME = 16 * 1024 * 1024  # largest backend chunk is 8 MB
HANDSHAKE_TIMEOUT = 15


def safe_path(filename):
    """A path inside RECEIVE_DIR that cannot escape it or overwrite a file."""
    name = os.path.basename(filename.replace("\\", "/")).strip(". ") or "file"
    stem, ext = os.path.splitext(name)
    path, n = os.path.join(RECEIVE_DIR, name), 1
    while os.path.exists(path):
        path, n = os.path.join(RECEIVE_DIR, f"{stem} ({n}){ext}"), n + 1
    return path


class ChatSession(QObject):
    """One connection, hosting or joining. Create a new one each time."""

    # kind, value: listening, secure, peer, message, info, progress,
    #              sent, error, closed
    event = pyqtSignal(str, object)

    def __init__(self, username):
        super().__init__()
        self.username = username
        self.peer_name = "Peer"
        self.conn = None
        self.key = None
        self.sending_file = False
        self._stop = threading.Event()
        self._outbox = queue.Queue()
        self._closer = None
        self._incoming = None  # state of the file being received

    # ---------- starting ----------
    def host(self):
        self._spawn(self._run_host)

    def join(self, ip, port):
        self._spawn(self._run_join, ip, port)

    def _spawn(self, target, *args):
        threading.Thread(target=target, args=args, daemon=True).start()

    def _emit(self, kind, value=None):
        if not self._stop.is_set():
            self.event.emit(kind, value)

    def _run_host(self):
        server = NavalServer(self.username)
        try:
            server.ip = server.get_local_ip()
            server.sock, server.port = server._bind_port(server.ip)
            server.sock.listen(1)
            server._start_mdns()
            self._emit("listening", (server.ip, server.port))

            server.sock.settimeout(0.5)  # so Leave can cancel the wait
            while not self._stop.is_set():
                try:
                    server.conn, _ = server.sock.accept()
                    break
                except socket.timeout:
                    continue
            if server.conn and not self._stop.is_set():
                self._chat(server.conn)
        except Exception as error:
            self._emit("error", str(error) or type(error).__name__)
        finally:
            server.stop()
            self._emit("closed")

    def _run_join(self, ip, port):
        sock = None
        try:
            sock = NavalClient(self.username)._create_socket()
            sock.settimeout(HANDSHAKE_TIMEOUT)
            sock.connect((ip, port))
            self._chat(sock)
        except Exception as error:
            self._emit("error", str(error) or type(error).__name__)
        finally:
            if sock:
                sock.close()
            self._emit("closed")

    # ---------- chatting ----------
    def _chat(self, conn):
        self.conn = conn
        conn.settimeout(HANDSHAKE_TIMEOUT)
        key, safety_code = app.handshake_auth(conn)
        conn.settimeout(None)
        if self._stop.is_set():
            return
        self.key = key
        os.makedirs(RECEIVE_DIR, exist_ok=True)

        self._spawn(self._write_loop)
        self._system(f"JOIN:{self.username}")
        self._system("READY")
        self._emit("secure", safety_code)
        self._spawn(self._tune)
        try:
            self._read_loop()
        finally:
            self._drop_incoming()
            self._outbox.put(None)

    def _system(self, text):
        self._outbox.put(("System", text.encode("utf-8")))

    def _write_loop(self):
        # Sends from one thread, so the UI never waits on the socket lock
        while (item := self._outbox.get()) is not None:
            try:
                app.send_frame(self.conn, *item)
            except OSError:
                break

    def _tune(self):
        try:
            app.TUNER.auto_tune(self.conn, app.send_system, queue.Queue())
            self._emit("info", f"Transfer mode: {app.TUNER.mode}")
        except OSError:
            pass

    def _read_loop(self):
        while not self._stop.is_set():
            header = transport.read_exactly(self.conn, 5)
            kind = protocol.d_type(header[0:1])
            length = protocol.d_length(header[1:5])
            if length > MAX_FRAME:
                raise ValueError("Peer sent an oversized frame")
            payload = bytes(transport.read_exactly(self.conn, length))

            if kind == 1:
                text = en.decrypt_msg(self.key, payload).decode("utf-8")
                self._emit("message", text)
            elif kind == 2:
                text = payload.decode("utf-8")
                if text.startswith("JOIN:"):
                    self.peer_name = text[5:]
                    self._emit("peer", self.peer_name)
                elif text.startswith("LEAVE:"):
                    self._emit("info", f"{text[6:]} left")
                    return
                elif text == "PING":
                    self._system("PONG")
                elif text == "PONG":
                    app.TUNER.handle_pong()
                elif text.startswith("TUNE"):
                    _, mode, chunk, size = text.split()
                    app.TUNER.mode = mode
                    app.TUNER.chunk_size = int(chunk)
                    app.TUNER.queue_size = int(size)
                elif text == "FILE_END":
                    if self._incoming:
                        self._incoming["file"].close()
                elif text.startswith("FILE_HASH:"):
                    self._finish_incoming(text[10:])
            elif kind == 3:
                self._file_frame(payload)

    # ---------- receiving files ----------
    def _file_frame(self, payload):
        if self._incoming is None:
            if payload.startswith(b"META:"):
                # META:<session>:<filename>:<size>, filename may contain ':'
                rest = payload.decode("utf-8").split(":", 2)[2]
                name, size = rest.rsplit(":", 1)
                path = safe_path(name)
                self._incoming = {
                    "path": path, "file": open(path, "wb"), "size": int(size),
                    "got": 0, "sha": hashlib.sha256(), "last": 0.0,
                }
            return
        inc = self._incoming
        chunk = en.decrypt_msg(self.key, payload)
        inc["got"] += len(chunk)
        if inc["got"] > inc["size"]:
            raise ValueError("Peer sent more data than announced")
        inc["file"].write(chunk)
        inc["sha"].update(chunk)
        if time.time() - inc["last"] > 0.2 or inc["got"] == inc["size"]:
            inc["last"] = time.time()
            self._emit("progress", ("Receiving", inc["got"], inc["size"]))

    def _finish_incoming(self, sender_hash):
        inc, self._incoming = self._incoming, None
        if not inc:
            return
        inc["file"].close()
        ok = inc["sha"].hexdigest() == sender_hash
        verdict = "verified" if ok else "CORRUPTED"
        self._emit("progress", None)
        self._emit("info", f"File saved to {inc['path']} ({verdict})")

    def _drop_incoming(self):
        inc, self._incoming = self._incoming, None
        if inc:
            inc["file"].close()
            os.remove(inc["path"])

    # ---------- sending ----------
    def send_text(self, text):
        self._outbox.put(("Text", en.encrypt_msg(self.key, text.encode("utf-8"))))

    def send_file(self, path):
        if self.sending_file:
            return False
        self.sending_file = True
        self._spawn(self._send_file, path)
        return True

    def _send_file(self, path):
        app.TUNER.begin_transfer()
        try:
            name = os.path.basename(path).replace(":", "_")  # CLI peers split on ':'
            size = os.path.getsize(path)
            sha = hashlib.sha256()
            sent, last = 0, 0.0
            with open(path, "rb") as f:
                meta = f"META:{app.TUNER.session_id}:{name}:{size}"
                app.send_frame(self.conn, "File", meta.encode("utf-8"))
                pending = deque()  # encrypt ahead while the previous chunk sends
                while not self._stop.is_set():
                    while len(pending) < 3 and (chunk := f.read(app.TUNER.chunk_size)):
                        sha.update(chunk)
                        pending.append((en.parallel_encrypt(self.key, chunk), len(chunk)))
                    if not pending:
                        break
                    future, raw_len = pending.popleft()
                    app.send_frame(self.conn, "File", future.result())
                    sent += raw_len
                    if time.time() - last > 0.2 or sent >= size:
                        last = time.time()
                        self._emit("progress", ("Sending", sent, size))
            if not self._stop.is_set():
                app.send_system(self.conn, "FILE_END")
                app.send_system(self.conn, f"FILE_HASH:{sha.hexdigest()}")
                self._emit("info", f"File sent: {name}")
        except Exception as error:
            self._emit("info", f"File send failed: {error}")
        finally:
            app.TUNER.end_transfer()
            self.sending_file = False
            self._emit("sent")

    # ---------- leaving ----------
    def close(self):
        """Returns immediately; returns the cleanup thread."""
        if self._closer is None:
            self._stop.set()
            self._closer = threading.Thread(target=self._close, daemon=True)
            self._closer.start()
        return self._closer

    def _close(self):
        if not self.conn:
            return
        if self.key:
            self._system(f"LEAVE:{self.username}")
            time.sleep(0.3)  # give the goodbye a moment to go out
        try:
            self.conn.shutdown(socket.SHUT_RDWR)  # unblocks reader and writer
        except OSError:
            pass
