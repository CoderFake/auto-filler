from PyQt6.QtCore import QSettings

from autofill.models.settings_model import SettingsModel


def _make_settings(tmp_path):
    ini_path = str(tmp_path / "settings.ini")
    return QSettings(ini_path, QSettings.Format.IniFormat)


def test_load_returns_empty_defaults_when_nothing_saved(tmp_path):
    model = SettingsModel(_make_settings(tmp_path))
    data = model.load()
    assert data == {
        "email": "",
        "password": "",
        "urls_text": "",
        "user_info_text": "",
    }


def test_save_then_load_round_trips(tmp_path):
    qsettings = _make_settings(tmp_path)
    model = SettingsModel(qsettings)
    model.save(
        email="a@b.com",
        password="hunter2",
        urls_text="https://example.com/register",
        user_info_text="Jane Doe",
    )

    reloaded = SettingsModel(qsettings)
    data = reloaded.load()
    assert data == {
        "email": "a@b.com",
        "password": "hunter2",
        "urls_text": "https://example.com/register",
        "user_info_text": "Jane Doe",
    }
