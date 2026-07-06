from PyQt6.QtCore import QSettings


class SettingsModel:
    def __init__(self, settings: QSettings):
        self._settings = settings

    def load(self) -> dict:
        return {
            "email": self._settings.value("email", ""),
            "password": self._settings.value("password", ""),
            "urls_text": self._settings.value("urls_text", ""),
            "user_info_text": self._settings.value("user_info_text", ""),
        }

    def save(self, email: str, password: str, urls_text: str, user_info_text: str) -> None:
        self._settings.setValue("email", email)
        self._settings.setValue("password", password)
        self._settings.setValue("urls_text", urls_text)
        self._settings.setValue("user_info_text", user_info_text)
        self._settings.sync()
