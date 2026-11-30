"""Start the native Boughshift desktop prototype."""

import argparse
import sys

from PySide6.QtWidgets import QApplication

from . import __version__
from .desktop import Desktop
from .workspace import Store


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--state-dir", help="Use a specific workspace storage directory.")
    parser.add_argument("--version", action="version", version=f"Boughshift {__version__}")
    args = parser.parse_args()
    app = QApplication([sys.argv[0]])
    app.setApplicationName("Boughshift")
    app.setDesktopFileName("io.github.opbsd.BoughshiftOS")
    app.setApplicationVersion(__version__)
    store = Store(args.state_dir) if args.state_dir else Store.default()
    window = Desktop(store)
    window.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
