"""Exercise a raster Qt surface against the headless Weston fixture."""
import os
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory
import time

PLUGIN = "/usr/lib/x86_64-linux-gnu/qt6/plugins/platforms/libqwayland-generic.so"


def verify_surface(protocol):
    buffer = re.search(r"wl_surface@(\d+)\.attach\(wl_buffer@(\d+),", protocol)
    if not buffer:
        raise RuntimeError("Qt did not attach a buffer")
    surface = buffer[1]
    before_buffer = protocol[:buffer.start()]
    xdg_surface = re.search(rf"new id xdg_surface@(\d+), wl_surface@{surface}\)", before_buffer)
    if not xdg_surface or not re.search(
        rf"xdg_surface@{xdg_surface[1]}\.configure\(", before_buffer
    ) or not re.search(rf"wl_shm_pool@\d+\.create_buffer\(new id wl_buffer@{buffer[2]},", before_buffer):
        raise RuntimeError("Qt did not attach a shared-memory buffer to a configured surface")
    commit = re.search(rf"wl_surface@{surface}\.commit\(", protocol[buffer.end():])
    if not commit or not re.search(
        rf"wl_surface@{surface}\.enter\(wl_output@", protocol[buffer.end() + commit.end():]
    ):
        raise RuntimeError("Weston did not map the committed Qt surface to its output")


def check_wayland(directory):
    runtime = Path(directory)
    socket = "rootweave-wayland"
    env = {
        "PATH": "/usr/bin:/bin",
        "HOME": os.environ["HOME"],
        "LC_ALL": "C",
        "XDG_RUNTIME_DIR": directory,
        "WAYLAND_DISPLAY": socket,
    }
    for binary in ("/usr/bin/qt-wayland-probe", PLUGIN):
        print(f"Guest loader for {binary}", flush=True)
        subprocess.run(["/lib64/ld-linux-x86-64.so.2", "--list", binary], env=env, check=True)
    weston_log = runtime / "weston.log"
    with weston_log.open("w") as log:
        compositor = subprocess.Popen(
            ["/usr/bin/weston", "--backend=headless-backend.so", "--use-pixman",
             "--shell=kiosk-shell.so", "--no-config", "--idle-time=0", f"--socket={socket}"],
            env=env, stdout=log, stderr=subprocess.STDOUT,
        )
        try:
            deadline = time.monotonic() + 10
            while not (runtime / socket).is_socket():
                if compositor.poll() is not None or time.monotonic() >= deadline:
                    raise RuntimeError("Weston did not open its Wayland socket")
                time.sleep(0.05)
            result = subprocess.run(
                ["/usr/bin/qt-wayland-probe", "-platform", "wayland"],
                env={**env, "WAYLAND_DEBUG": "client", "QT_DEBUG_PLUGINS": "1",
                     "QT_WAYLAND_DISABLE_WINDOWDECORATION": "1"},
                stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=15,
            )
            print(result.stdout, end="", flush=True)
            result.check_returncode()
            if f'"{PLUGIN}" loaded library' not in result.stdout:
                raise RuntimeError("Qt did not load the staged Wayland platform plugin")
            verify_surface(result.stdout)
        finally:
            if compositor.poll() is None:
                compositor.terminate()
                try:
                    compositor.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    compositor.kill()
                    compositor.wait()
            print(weston_log.read_text(), end="", flush=True)

    print(f"Qt Wayland surface mapped by Weston as UID {os.getuid()}")


if __name__ == "__main__":
    if os.getuid() != 1000:
        raise SystemExit("The Wayland trial requires UID 1000")
    with TemporaryDirectory(prefix="rootweave-wayland-") as directory:
        check_wayland(directory)
