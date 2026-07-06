from PyQt6.QtCore import QThread, pyqtSignal
from selenium import webdriver

from autofill.automation.form_filler import fill_form
from autofill.models.person import Person


class BrowserWorker(QThread):
    log = pyqtSignal(str)
    finished_all = pyqtSignal()

    def __init__(self, person: Person, urls: list[str]):
        super().__init__()
        self.person = person
        self.urls = urls

    def run(self) -> None:
        driver = webdriver.Chrome()

        for index, url in enumerate(self.urls):
            try:
                if index > 0:
                    driver.switch_to.new_window("tab")
                driver.get(url)
                self.log.emit(f"Opened {url}")

                for line in fill_form(driver, self.person):
                    self.log.emit(f"[{url}] {line}")
            except Exception as exc:
                self.log.emit(f"Error on {url}: {exc}")

        self.finished_all.emit()
