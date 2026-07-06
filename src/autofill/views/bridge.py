from PyQt6.QtCore import QObject, pyqtProperty, pyqtSignal, pyqtSlot


class Bridge(QObject):
    """QObject exposed to QML as the `bridge` context property.

    Presents the same interface AppController expects from any view:
    a `run_requested` signal plus `append_log`/`set_running`/`populate`
    methods, so the QML view is a drop-in replacement for the old QWidget
    view with no controller changes required.
    """

    run_requested = pyqtSignal(str, str, str, str)  # email, password, user_info_text, urls_text

    logTextChanged = pyqtSignal()
    runningChanged = pyqtSignal()
    savedEmailChanged = pyqtSignal()
    savedPasswordChanged = pyqtSignal()
    savedUrlsTextChanged = pyqtSignal()
    savedUserInfoTextChanged = pyqtSignal()

    def __init__(self):
        super().__init__()
        self._log_text = ""
        self._running = False
        self._saved_email = ""
        self._saved_password = ""
        self._saved_urls_text = ""
        self._saved_user_info_text = ""

    @pyqtProperty(str, notify=logTextChanged)
    def logText(self) -> str:
        return self._log_text

    @pyqtProperty(bool, notify=runningChanged)
    def running(self) -> bool:
        return self._running

    @pyqtProperty(str, notify=savedEmailChanged)
    def savedEmail(self) -> str:
        return self._saved_email

    @pyqtProperty(str, notify=savedPasswordChanged)
    def savedPassword(self) -> str:
        return self._saved_password

    @pyqtProperty(str, notify=savedUrlsTextChanged)
    def savedUrlsText(self) -> str:
        return self._saved_urls_text

    @pyqtProperty(str, notify=savedUserInfoTextChanged)
    def savedUserInfoText(self) -> str:
        return self._saved_user_info_text

    @pyqtSlot(str, str, str, str)
    def requestRun(self, email: str, password: str, user_info_text: str, urls_text: str) -> None:
        self.run_requested.emit(email, password, user_info_text, urls_text)

    def append_log(self, line: str) -> None:
        self._log_text = f"{self._log_text}\n{line}" if self._log_text else line
        self.logTextChanged.emit()

    @pyqtSlot()
    def clearLog(self) -> None:
        self._log_text = ""
        self.logTextChanged.emit()

    def set_running(self, running: bool) -> None:
        self._running = running
        self.runningChanged.emit()

    def populate(self, email: str, password: str, urls_text: str, user_info_text: str) -> None:
        self._saved_email = email
        self._saved_password = password
        self._saved_urls_text = urls_text
        self._saved_user_info_text = user_info_text
        self.savedEmailChanged.emit()
        self.savedPasswordChanged.emit()
        self.savedUrlsTextChanged.emit()
        self.savedUserInfoTextChanged.emit()
