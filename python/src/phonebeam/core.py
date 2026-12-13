"""PhoneBeam wire protocol, host side, over the Piping Server relay.

Matches the web app (app/index.html): every message is
    12-byte IV || AES-256-GCM(type byte || payload), additional data = direction + counter
Types: 0 relay hello (AAD "hello"), 1 file start (JSON), 2 file chunk, 3 text, 5 hello/resume (JSON).
"""
from __future__ import annotations

import base64
import hashlib
import json
import os
import queue
import secrets
import threading
import time
import urllib.error
import urllib.request
from dataclasses import dataclass, field
from typing import Callable, Optional

from cryptography.hazmat.primitives.ciphers.aead import AESGCM

WEB_APP = "https://official-satyam-tiwari.github.io/phonebeam/"
RELAY = "https://ppng.io/"
CHUNK = 256 * 1024
UA = {"User-Agent": "phonebeam-cli"}


def b64u(b: bytes) -> str:
    return base64.urlsafe_b64encode(b).rstrip(b"=").decode()


def rid(n: int) -> str:
    return b64u(secrets.token_bytes(n)).replace("-", "x").replace("_", "x").lower()


EMOJI = ['🍎','🚀','🐙','🌵','🎸','🦊','🍩','⚡','🌈','🐢','🎈','🔭','🍄','🐝','🧊','🎲','🦉','🌻','🍉','🛸','🐳','🔥','🍀','🎯','🦄','🍕','🌙','🐧','🎧','🧲','🥑','🪐']


def fingerprint(raw: bytes) -> str:
    h = hashlib.sha256(raw).digest()
    return "".join(EMOJI[h[i] % 32] for i in range(4))


def http(url: str, data: Optional[bytes] = None, timeout: float = 600) -> bytes:
    req = urllib.request.Request(url, data=data, method="POST" if data is not None else "GET", headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


@dataclass
class Incoming:
    meta: dict
    path: str
    got: int = 0
    done: bool = False


@dataclass
class Beam:
    """One beam hosted from the terminal. Call wait(), then send_file()/send_text()."""
    on_event: Callable[[str, dict], None] = lambda kind, info: None
    out_dir: str = "."
    raw: bytes = field(default_factory=lambda: secrets.token_bytes(32))
    beam_id: str = field(default_factory=lambda: "beam-" + rid(9))

    def __post_init__(self):
        self.aes = AESGCM(self.raw)
        self.prefix = RELAY + "beam-" + b64u(hashlib.sha256(b"beam-relay:" + self.raw).digest())[:32]
        self.link = f"{WEB_APP}?relay#{self.beam_id}.{b64u(self.raw)}"
        self.emoji = fingerprint(self.raw)
        self.lock = threading.Lock()
        self.connected = threading.Event()
        self.peer_have: dict = {}
        self.peer_name = "phone"
        self.incoming: dict[str, Incoming] = {}
        self.cur: Optional[Incoming] = None
        self.epoch = -1
        self.base = ""
        self.sctr = self.rctr = self.out_seq = 0
        self.alive = False
        threading.Thread(target=self._hellos, daemon=True).start()

    # ---------- crypto ----------
    def _seal(self, aad: str, typ: int, payload: bytes) -> bytes:
        iv = os.urandom(12)
        return iv + self.aes.encrypt(iv, bytes([typ]) + payload, aad.encode())

    def _open(self, aad: str, buf: bytes) -> tuple[int, bytes]:
        pt = self.aes.decrypt(buf[:12], buf[12:], aad.encode())
        return pt[0], pt[1:]

    # ---------- connection ----------
    def _hellos(self):
        """Wait for devices announcing themselves on the relay (one GET answers one POST)."""
        while True:
            try:
                buf = http(self.prefix + "-hello")
                _, data = self._open("hello", buf)
                h = json.loads(data)
                gid, e = str(h["gid"]), int(h["e"])
                if not gid.isalnum() or e < self.epoch:
                    continue
            except Exception:
                time.sleep(2)
                continue
            with self.lock:
                self.epoch, self.base = e, f"{self.prefix}-{gid}-{e}"
                self.sctr = self.rctr = self.out_seq = 0
                self.alive = True
                gen = self.epoch
            have = [{"fid": i.meta["fid"], "got": i.got} for i in self.incoming.values() if not i.done]
            self._send(5, json.dumps({"name": "💻 Terminal", "have": have}).encode())
            threading.Thread(target=self._recv_loop, args=(gen,), daemon=True).start()

    def _send(self, typ: int, payload: bytes):
        with self.lock:
            msg = self._seal("h" + str(self.sctr), typ, payload)
            url = f"{self.base}-h-{self.out_seq}"
            self.sctr += 1
            self.out_seq += 1
        for _ in range(5):
            try:
                http(url, msg)
                return
            except Exception:
                time.sleep(1)
        self.alive = False
        raise ConnectionError("relay connection lost")

    def _recv_loop(self, gen: int):
        seq = 0
        while self.epoch == gen:
            try:
                buf = http(f"{self.base}-g-{seq}")
            except Exception:
                time.sleep(1)
                continue
            seq += 1
            try:
                typ, data = self._open("g" + str(self.rctr), buf)
            except Exception:
                self.on_event("error", {"msg": "decryption failed: wrong key or tampered data"})
                return
            self.rctr += 1
            self._on_message(typ, data)

    def _on_message(self, typ: int, data: bytes):
        if typ == 5:
            h = json.loads(data)
            self.peer_name = str(h.get("name", "phone"))[:40]
            self.peer_have = {x["fid"]: x["got"] for x in h.get("have", [])}
            self.connected.set()
            self.on_event("connected", {"name": self.peer_name})
        elif typ == 1:
            meta = json.loads(data)
            inc = self.incoming.get(meta["fid"])
            if not (inc and not inc.done and meta.get("offset") == inc.got):
                name = os.path.basename(str(meta["name"]).replace("\\", "/")) or "file"
                path = unique_path(os.path.join(self.out_dir, name))
                inc = Incoming(meta, path)
                open(path, "wb").close()
                self.incoming[meta["fid"]] = inc
            self.cur = inc
            self.on_event("recv-start", {"name": os.path.basename(inc.path), "size": meta["size"]})
            if meta["size"] == 0:
                self._finish()
        elif typ == 2 and self.cur and not self.cur.done:
            with open(self.cur.path, "ab") as f:
                f.write(data)
            self.cur.got += len(data)
            self.on_event("recv-progress", {"got": self.cur.got, "size": self.cur.meta["size"]})
            if self.cur.got >= self.cur.meta["size"]:
                self._finish()
        elif typ == 3:
            self.on_event("text", {"text": data.decode("utf-8", "replace")})

    def _finish(self):
        self.cur.done = True
        self.on_event("recv-done", {"path": self.cur.path, "size": self.cur.got})
        self.cur = None

    # ---------- public API ----------
    def wait(self, timeout: Optional[float] = None) -> bool:
        return self.connected.wait(timeout)

    def send_text(self, text: str):
        self._send(3, text.encode())

    def send_file(self, path: str, progress: Callable[[int, int], None] = lambda a, b: None):
        size = os.path.getsize(path)
        fid = rid(8)
        while True:
            self.connected.wait()
            off = min(self.peer_have.pop(fid, 0), size)
            try:
                self._send(1, json.dumps({"fid": fid, "name": os.path.basename(path), "size": size, "type": "", "offset": off}).encode())
                with open(path, "rb") as f:
                    f.seek(off)
                    while off < size:
                        chunk = f.read(CHUNK)
                        self._send(2, chunk)
                        off += len(chunk)
                        progress(off, size)
                return
            except ConnectionError:
                self.connected.clear()  # the phone reconnects with a new hello; then we resume
                self.on_event("paused", {})


def unique_path(path: str) -> str:
    base, ext = os.path.splitext(path)
    i = 1
    while os.path.exists(path):
        path = f"{base} ({i}){ext}"
        i += 1
    return path
