"""phonebeam: send files and text between this terminal and your phone, end-to-end encrypted.

  phonebeam send report.pdf photo.jpg   send files, then exit
  phonebeam text "hello"                send a text or link
  phonebeam receive -o Downloads        save whatever the phone sends
  phonebeam                             interactive: receive, and type a file path or text to send
  phonebeam open                        open the PhoneBeam web app in your browser
"""
from __future__ import annotations

import argparse
import os
import sys
import threading
import webbrowser

from . import __version__
from .core import WEB_APP, Beam


def human(n: float) -> str:
    for unit in ("B", "KB", "MB", "GB"):
        if n < 1024 or unit == "GB":
            return f"{n:.0f} {unit}" if unit == "B" else f"{n:.1f} {unit}"
        n /= 1024
    return f"{n:.1f} GB"


def bar(done: int, total: int, width: int = 28) -> str:
    p = done / total if total else 1
    return "[" + "#" * int(p * width) + "-" * (width - int(p * width)) + f"] {p * 100:5.1f}%  {human(done)}/{human(total)}"


def show_qr(link: str):
    try:
        import qrcode
        qr = qrcode.QRCode(border=2, error_correction=qrcode.constants.ERROR_CORRECT_L)
        qr.add_data(link)
        qr.make(fit=True)
        qr.print_ascii(invert=True)
    except Exception:
        print("(install 'qrcode' to see a QR code here)")


def make_beam(out_dir: str) -> Beam:
    printing = threading.Lock()

    def on_event(kind: str, info: dict):
        with printing:
            if kind == "connected":
                print(f"\r✔ Connected to {info['name']} (end-to-end encrypted relay)          ")
            elif kind == "recv-start":
                print(f"↓ receiving {info['name']} ({human(info['size'])})")
            elif kind == "recv-progress":
                print("\r  " + bar(info["got"], info["size"]), end="", flush=True)
            elif kind == "recv-done":
                print(f"\r✔ saved {info['path']} ({human(info['size'])})" + " " * 30)
            elif kind == "text":
                print(f"💬 {info['text']}")
            elif kind == "paused":
                print("\n… connection lost, waiting for the phone to reconnect (the transfer will resume)")
            elif kind == "error":
                print(f"✖ {info['msg']}")

    os.makedirs(out_dir, exist_ok=True)
    beam = Beam(on_event=on_event, out_dir=out_dir)
    show_qr(beam.link)
    print(f"\nScan the QR code with your phone, or open this link on it:\n  {beam.link}\n")
    print(f"Check that the phone shows the same emoji: {beam.emoji}")
    print("Waiting for your phone…", end="", flush=True)
    return beam


def send_files(beam: Beam, paths: list[str]):
    for p in paths:
        print(f"↑ sending {os.path.basename(p)} ({human(os.path.getsize(p))})")
        beam.send_file(p, lambda a, b: print("\r  " + bar(a, b), end="", flush=True))
        print(f"\r✔ sent {os.path.basename(p)}" + " " * 50)


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        try:
            sys.stdout.reconfigure(encoding="utf-8")
        except Exception:
            pass
    ap = argparse.ArgumentParser(prog="phonebeam", description="Send files and text between this computer and your phone, end-to-end encrypted. Pairs by QR code with the PhoneBeam web app; no app needed on the phone.", epilog=f"Web app: {WEB_APP}")
    ap.add_argument("--version", action="version", version=f"phonebeam {__version__}")
    sub = ap.add_subparsers(dest="cmd")
    s = sub.add_parser("send", help="send files to your phone")
    s.add_argument("files", nargs="+")
    t = sub.add_parser("text", help="send a text or link to your phone")
    t.add_argument("text", nargs="+")
    r = sub.add_parser("receive", help="save files your phone sends")
    r.add_argument("-o", "--out", default=".", help="folder to save into (default: current folder)")
    sub.add_parser("open", help="open the PhoneBeam web app in your browser")
    i = sub.add_parser("chat", help="interactive mode (the default)")
    i.add_argument("-o", "--out", default=".")
    a = ap.parse_args(argv)

    if a.cmd == "open":
        webbrowser.open(WEB_APP)
        return 0
    if a.cmd == "send":
        missing = [f for f in a.files if not os.path.isfile(f)]
        if missing:
            ap.error("not a file: " + ", ".join(missing))
    try:
        beam = make_beam(getattr(a, "out", "."))
        beam.wait()
        if a.cmd == "send":
            send_files(beam, a.files)
            print("Done. Keep the page open on your phone to save the files.")
            return 0
        if a.cmd == "text":
            beam.send_text(" ".join(a.text))
            print("✔ sent")
            return 0
        if a.cmd == "receive":
            print("Receiving. Press Ctrl+C to stop.")
            threading.Event().wait()
        # interactive
        print("Type a file path to send it, or any text to send as a message. Ctrl+C to quit.")
        for line in sys.stdin:
            line = line.strip().strip('"')
            if not line:
                continue
            if os.path.isfile(line):
                send_files(beam, [line])
            else:
                beam.send_text(line)
                print("✔ sent")
        return 0
    except KeyboardInterrupt:
        print("\nBye.")
        return 130


if __name__ == "__main__":
    sys.exit(main())
