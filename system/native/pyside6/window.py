"""Submit a raster surface using the PySide6 wheel's private Qt."""
import sys

import PySide6
import shiboken6
from PySide6.QtCore import QPoint, QRect, QTimer, qVersion
from PySide6.QtGui import QBackingStore, QColor, QGuiApplication, QPainter, QRegion, QWindow


class ProbeWindow(QWindow):
    def __init__(self):
        super().__init__()
        self.backing_store = QBackingStore(self)
        self.submitted = False
        self.resize(160, 96)
        self.setTitle("RootWeave PySide6 Wayland probe")

    def exposeEvent(self, event):
        if not self.isExposed() or self.submitted:
            return

        self.backing_store.resize(self.size())
        pixels = QRect(QPoint(), self.size())
        region = QRegion(pixels)
        self.backing_store.beginPaint(region)
        with QPainter(self.backing_store.paintDevice()) as painter:
            painter.fillRect(pixels, QColor(35, 91, 126))
        self.backing_store.endPaint()
        self.backing_store.flush(region)
        self.submitted = True
        QTimer.singleShot(1000, QGuiApplication.instance().quit)


def main():
    app = QGuiApplication(sys.argv)
    if app.platformName() != "wayland" or qVersion() != PySide6.__version__:
        return 2
    if shiboken6.__version__ != PySide6.__version__:
        return 2

    print(f"CPython {sys.version.split()[0]}, PySide6 {PySide6.__version__}, "
          f"Qt {qVersion()} platform {app.platformName()}", flush=True)
    window = ProbeWindow()
    window.show()
    QTimer.singleShot(10000, lambda: app.exit(3))
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
