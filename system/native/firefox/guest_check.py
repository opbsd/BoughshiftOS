"""Verify that upstream Firefox can render a local page in the offline guest."""

import os
from pathlib import Path
import struct
import subprocess
from tempfile import TemporaryDirectory


FIREFOX = "/opt/firefox/firefox"
WIDTH = 320
HEIGHT = 200


def main():
    if os.getuid() != 1000:
        raise RuntimeError("The Firefox probe requires the regular guest user")
    with TemporaryDirectory(prefix="rootweave-firefox-") as directory:
        work = Path(directory)
        profile = work / "profile"
        profile.mkdir()
        page = work / "probe.html"
        page.write_text(
            '<!doctype html><meta charset="utf-8"><title>RootWeave Firefox ABI probe</title>'
            '<body style="background:#1b344b;color:white"><h1>RootWeave</h1></body>',
            encoding="utf-8",
        )
        screenshot = work / "probe.png"
        env = os.environ | {"HOME": directory, "XDG_RUNTIME_DIR": directory, "LC_ALL": "C"}
        subprocess.run([FIREFOX, "--version"], env=env, check=True, timeout=30)
        subprocess.run(
            [FIREFOX, "--headless", "--no-remote", "--profile", str(profile),
             "--window-size", f"{WIDTH},{HEIGHT}", "--screenshot", str(screenshot), page.as_uri()],
            env=env, check=True, timeout=150,
        )
        png = screenshot.read_bytes()
        header = b"\x89PNG\r\n\x1a\n" + struct.pack(">I4sII", 13, b"IHDR", WIDTH, HEIGHT)
        if not png.startswith(header) or not png.endswith(b"IEND\xaeB\x60\x82"):
            raise RuntimeError("Firefox did not write the expected PNG screenshot")
        print(f"Firefox rendered a local page as UID 1000 ({WIDTH}x{HEIGHT}, {len(png)} bytes)")


if __name__ == "__main__":
    main()
