from PyQt6.QtCore import QSettings, QThread, pyqtSignal

from autofill.controllers.app_controller import AppController
from autofill.models.settings_model import SettingsModel
from autofill.views.bridge import Bridge


class FakeWorker(QThread):
    log = pyqtSignal(str)
    finished_all = pyqtSignal()

    def __init__(self, person, urls):
        super().__init__()
        self.person = person
        self.urls = urls
        FakeWorker.last_instance = self

    def run(self):
        self.log.emit("fake worker ran")
        self.finished_all.emit()


def _make_settings_model(tmp_path):
    ini_path = str(tmp_path / "settings.ini")
    return SettingsModel(QSettings(ini_path, QSettings.Format.IniFormat))


def test_run_requested_with_missing_fields_logs_error_and_does_not_start_worker(qtbot, tmp_path):
    view = Bridge()
    settings_model = _make_settings_model(tmp_path)
    FakeWorker.last_instance = None

    controller = AppController(view, settings_model, worker_factory=FakeWorker)  # noqa: F841 (kept alive intentionally)

    view.run_requested.emit("", "", "", "")

    assert "required" in view.logText
    assert FakeWorker.last_instance is None


def test_run_requested_with_valid_fields_builds_person_and_starts_worker(qtbot, tmp_path):
    view = Bridge()
    settings_model = _make_settings_model(tmp_path)
    FakeWorker.last_instance = None

    controller = AppController(view, settings_model, worker_factory=FakeWorker)  # noqa: F841 (kept alive intentionally)

    view.run_requested.emit(
        "a@b.com",
        "hunter2",
        "Stephanie Santana\nhttps://www.instagram.com/glamzilla/",
        "https://af.uppromote.com/lanyspace/register",
    )

    with qtbot.waitSignal(FakeWorker.last_instance.finished_all, timeout=1000):
        FakeWorker.last_instance.start()

    worker = FakeWorker.last_instance
    assert worker.person.first_name == "Stephanie"
    assert worker.person.last_name == "Santana"
    assert worker.person.instagram == "glamzilla"
    assert worker.person.email == "a@b.com"
    assert worker.person.password == "hunter2"
    assert worker.urls == ["https://af.uppromote.com/lanyspace/register"]
    assert "Stephanie" in view.logText


def test_run_requested_saves_settings(qtbot, tmp_path):
    view = Bridge()
    settings_model = _make_settings_model(tmp_path)

    controller = AppController(view, settings_model, worker_factory=FakeWorker)  # noqa: F841 (kept alive intentionally)

    view.run_requested.emit(
        "a@b.com", "hunter2", "Jane Doe", "https://example.com/register"
    )

    reloaded = settings_model.load()
    assert reloaded["email"] == "a@b.com"
    assert reloaded["urls_text"] == "https://example.com/register"


def test_controller_populates_view_from_saved_settings_on_construction(qtbot, tmp_path):
    settings_model = _make_settings_model(tmp_path)
    settings_model.save(
        email="saved@b.com",
        password="savedpw",
        urls_text="https://saved.example/register",
        user_info_text="Saved Person",
    )

    view = Bridge()
    controller = AppController(view, settings_model, worker_factory=FakeWorker)  # noqa: F841 (kept alive intentionally)

    assert view.savedEmail == "saved@b.com"
    assert view.savedUrlsText == "https://saved.example/register"
