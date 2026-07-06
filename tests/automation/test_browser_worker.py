import pytest

from autofill.automation import browser_worker as browser_worker_module
from autofill.automation.browser_worker import BrowserWorker
from autofill.models.person import Person


class FakeElement:
    def get_attribute(self, name):
        return None

    def is_displayed(self):
        return True

    def clear(self):
        pass

    def send_keys(self, text):
        pass


class FakeDriver:
    def __init__(self):
        self.get_calls = []
        self.new_window_calls = 0
        self.quit_called = False
        self.switch_to = self  # driver.switch_to.new_window(...)

    def get(self, url):
        self.get_calls.append(url)

    def new_window(self, kind):
        self.new_window_calls += 1

    def find_element(self, by, value):
        return FakeElement()

    def quit(self):
        self.quit_called = True


@pytest.fixture
def fake_driver(monkeypatch):
    driver = FakeDriver()
    monkeypatch.setattr(browser_worker_module.webdriver, "Chrome", lambda: driver)
    return driver


def test_opens_first_url_in_current_tab_and_rest_in_new_tabs(fake_driver, qtbot):
    urls = ["https://a.example/register", "https://b.example/register"]
    worker = BrowserWorker(Person(first_name="Jane"), urls)

    worker.run()

    assert fake_driver.get_calls == urls
    assert fake_driver.new_window_calls == 1


def test_never_quits_the_driver(fake_driver, qtbot):
    worker = BrowserWorker(Person(), ["https://a.example/register"])
    worker.run()
    assert fake_driver.quit_called is False


def test_emits_log_signal_for_each_step(fake_driver, qtbot):
    worker = BrowserWorker(Person(instagram="glamzilla"), ["https://a.example/register"])
    received = []
    worker.log.connect(received.append)

    worker.run()

    assert any("Opened https://a.example/register" in line for line in received)
    assert any("filled instagram" in line for line in received)


def test_emits_finished_all_after_processing_every_url(fake_driver, qtbot):
    worker = BrowserWorker(Person(), ["https://a.example/register"])
    with qtbot.waitSignal(worker.finished_all, timeout=1000):
        worker.run()


def test_one_bad_url_does_not_stop_the_others(fake_driver, monkeypatch, qtbot):
    def failing_get(url):
        if "bad" in url:
            raise RuntimeError("boom")
        fake_driver.get_calls.append(url)

    monkeypatch.setattr(fake_driver, "get", failing_get)

    worker = BrowserWorker(Person(), ["https://bad.example", "https://good.example"])
    received = []
    worker.log.connect(received.append)

    worker.run()

    assert any("Error" in line and "bad.example" in line for line in received)
    assert fake_driver.get_calls == ["https://good.example"]
