import sys
from pathlib import Path

from PyQt6.QtCore import QSettings, QUrl
from PyQt6.QtGui import QGuiApplication, QIcon
from PyQt6.QtQml import QQmlApplicationEngine

from autofill.controllers.app_controller import AppController
from autofill.models.settings_model import SettingsModel
from autofill.views.bridge import Bridge


def _base_dir() -> Path:
    """Root for bundled resources in both dev and frozen (PyInstaller) builds.

    When frozen, data files are unpacked under `sys._MEIPASS`; in a source
    checkout they live under the `src/` tree next to the package.
    """
    if getattr(sys, "frozen", False):
        return Path(sys._MEIPASS)  # type: ignore[attr-defined]
    return Path(__file__).resolve().parent.parent  # .../src


def _qml_dir() -> Path:
    return _base_dir() / "autofill" / "views" / "qml"


def _icon_path() -> Path:
    return _base_dir() / "static" / "img" / "app.ico"


QML_MAIN = _qml_dir() / "Main.qml"


def main() -> None:
    app = QGuiApplication(sys.argv)

    icon = _icon_path()
    if icon.exists():
        app.setWindowIcon(QIcon(str(icon)))

    bridge = Bridge()
    engine = QQmlApplicationEngine()
    engine.rootContext().setContextProperty("bridge", bridge)
    engine.load(QUrl.fromLocalFile(str(QML_MAIN)))

    if not engine.rootObjects():
        sys.exit(-1)

    settings_model = SettingsModel(QSettings("AutoFill", "UpPromoteFiller"))
    controller = AppController(bridge, settings_model)  # noqa: F841 (kept alive for the app's lifetime)

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
