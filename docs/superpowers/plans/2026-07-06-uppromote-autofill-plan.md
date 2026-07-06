# UpPromote Affiliate Registration Auto-Filler Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a PyQt6 + Selenium Windows desktop tool that parses one person's name + social links, then opens one Chrome window with one tab per registration URL and auto-fills each UpPromote affiliate registration form, leaving every tab open for manual review/submit.

**Architecture:** MVC. `models/` holds the pure, Qt-free `Person` dataclass and `parse_user_info()` parser plus a thin `QSettings` wrapper. `views/main_window.py` is a dumb PyQt6 widget that only emits/receives signals. `controllers/app_controller.py` is the sole module wiring view signals to model parsing and to `automation/browser_worker.py`, which owns the Selenium Chrome driver. `automation/field_map.py` and `models/parser.py`'s `DOMAIN_RULES` are declarative registries — adding a new social platform later is one dataclass field + one line in each registry, no new branching logic.

**Tech Stack:** Python 3.12, `uv` for env/deps, PyQt6, Selenium 4 (Selenium Manager, no manual chromedriver), pytest + pytest-qt for tests.

---

Reference spec: `docs/superpowers/specs/2026-07-06-uppromote-autofill-design.md`. Read it before starting if anything below is unclear.

This project is **not** a git repository (confirmed with the user — no git for this project), so there are no commit steps in this plan. Just run each step and verify the expected output before moving to the next.

## Task 1: Project scaffolding

**Files:**
- Create: `pyproject.toml` (via `uv init`)
- Create: `src/autofill/__init__.py`
- Create: `src/autofill/models/__init__.py`
- Create: `src/autofill/views/__init__.py`
- Create: `src/autofill/controllers/__init__.py`
- Create: `src/autofill/automation/__init__.py`
- Create: `tests/models/__init__.py`
- Create: `tests/views/__init__.py`
- Create: `tests/controllers/__init__.py`
- Create: `tests/automation/__init__.py`

- [ ] **Step 1: Initialize the uv project (src layout, packaged)**

Run:
```bash
cd /Users/hoangdieu/Downloads/auto-fill
uv init --package --name autofill --python 3.12
```
Expected: creates `pyproject.toml`, `src/autofill/__init__.py`, and a `.python-version` file. `uv init` also creates a git repo by default — if it does, remove the auto-created `.git` directory since this project intentionally has no git:
```bash
rm -rf /Users/hoangdieu/Downloads/auto-fill/.git
```

- [ ] **Step 2: Add runtime and dev dependencies**

Run:
```bash
uv add pyqt6 selenium
uv add --dev pytest pytest-qt
```
Expected: `pyproject.toml` gains `dependencies = ["pyqt6>=...", "selenium>=4.6"]` and a `[dependency-groups] dev = ["pytest>=...", "pytest-qt>=..."]` section (or `[tool.uv]` dev-dependencies, depending on uv version). `uv.lock` is created/updated.

- [ ] **Step 3: Create the package subpackage directories**

Run:
```bash
mkdir -p src/autofill/models src/autofill/views src/autofill/controllers src/autofill/automation
touch src/autofill/models/__init__.py src/autofill/views/__init__.py src/autofill/controllers/__init__.py src/autofill/automation/__init__.py
mkdir -p tests/models tests/views tests/controllers tests/automation
touch tests/__init__.py tests/models/__init__.py tests/views/__init__.py tests/controllers/__init__.py tests/automation/__init__.py
```
Expected: `ls -R src/autofill tests` shows the four subpackages under both `src/autofill` and `tests`, each with an empty `__init__.py`.

- [ ] **Step 4: Verify the environment runs**

Run:
```bash
uv run python -c "import PyQt6.QtWidgets, selenium; print('ok')"
```
Expected: prints `ok` with no import errors.

---

## Task 2: `Person` dataclass

**Files:**
- Create: `src/autofill/models/person.py`
- Test: `tests/models/test_person.py`

- [ ] **Step 1: Write the failing test**

```python
# tests/models/test_person.py
from autofill.models.person import Person


def test_person_defaults_to_empty_strings():
    person = Person()
    assert person.first_name == ""
    assert person.last_name == ""
    assert person.email == ""
    assert person.password == ""
    assert person.website == ""
    assert person.instagram == ""
    assert person.tiktok == ""
    assert person.facebook == ""
    assert person.twitter == ""
    assert person.youtube == ""


def test_person_accepts_keyword_overrides():
    person = Person(first_name="Stephanie", last_name="Santana", instagram="glamzilla")
    assert person.first_name == "Stephanie"
    assert person.last_name == "Santana"
    assert person.instagram == "glamzilla"
```

- [ ] **Step 2: Run test to verify it fails**

Run: `uv run pytest tests/models/test_person.py -v`
Expected: FAIL with `ModuleNotFoundError: No module named 'autofill.models.person'`

- [ ] **Step 3: Write the implementation**

```python
# src/autofill/models/person.py
from dataclasses import dataclass


@dataclass
class Person:
    first_name: str = ""
    last_name: str = ""
    email: str = ""
    password: str = ""
    website: str = ""
    instagram: str = ""
    tiktok: str = ""
    facebook: str = ""
    twitter: str = ""
    youtube: str = ""
```

- [ ] **Step 4: Run test to verify it passes**

Run: `uv run pytest tests/models/test_person.py -v`
Expected: `2 passed`

---

## Task 3: `parse_user_info()` parser with `DOMAIN_RULES` registry

**Files:**
- Create: `src/autofill/models/parser.py`
- Test: `tests/models/test_parser.py`

- [ ] **Step 1: Write the failing tests**

```python
# tests/models/test_parser.py
from autofill.models.parser import parse_user_info

SAMPLE = """
Stephanie Santana

https://www.instagram.com/glamzilla/
https://www.tiktok.com/@glamzilla
https://www.youtube.com/@GLAMZILLA
https://www.facebook.com/glamzilla
https://x.com/itsglamzilla
"""


def test_parses_full_sample():
    person = parse_user_info(SAMPLE)
    assert person.first_name == "Stephanie"
    assert person.last_name == "Santana"
    assert person.instagram == "glamzilla"
    assert person.tiktok == "glamzilla"
    assert person.youtube == "@GLAMZILLA"
    assert person.facebook == "https://www.facebook.com/glamzilla"
    assert person.twitter == "https://x.com/itsglamzilla"
    assert person.website == ""


def test_splits_multi_word_last_name():
    person = parse_user_info("Mary Jane Watson\nhttps://www.instagram.com/mj/")
    assert person.first_name == "Mary"
    assert person.last_name == "Jane Watson"


def test_unmatched_url_falls_back_to_website():
    person = parse_user_info("Jane Doe\nhttps://janedoe.com/blog")
    assert person.website == "janedoe.com/blog"


def test_twitter_com_domain_also_maps_to_twitter_attr():
    person = parse_user_info("Jane Doe\nhttps://twitter.com/janedoe")
    assert person.twitter == "https://twitter.com/janedoe"


def test_first_matched_website_wins_over_later_unmatched_urls():
    person = parse_user_info(
        "Jane Doe\nhttps://janedoe.com/blog\nhttps://another-site.com/page"
    )
    assert person.website == "janedoe.com/blog"
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `uv run pytest tests/models/test_parser.py -v`
Expected: FAIL with `ModuleNotFoundError: No module named 'autofill.models.parser'`

- [ ] **Step 3: Write the implementation**

```python
# src/autofill/models/parser.py
from dataclasses import dataclass
from typing import Callable
from urllib.parse import urlsplit

from autofill.models.person import Person


def _path_segment_stripped(url: str) -> str:
    """Last path segment with surrounding slashes and a leading '@' removed."""
    path = urlsplit(url).path.strip("/")
    return path.lstrip("@")


def _path_after_domain(url: str) -> str:
    """Full path after the domain, surrounding slashes removed, '@' kept."""
    return urlsplit(url).path.strip("/")


def _full_url(url: str) -> str:
    return url


@dataclass(frozen=True)
class DomainRule:
    domain_substr: str
    person_attr: str
    extract: Callable[[str], str]


DOMAIN_RULES: list[DomainRule] = [
    DomainRule("instagram.com", "instagram", _path_segment_stripped),
    DomainRule("tiktok.com", "tiktok", _path_segment_stripped),
    DomainRule("facebook.com", "facebook", _full_url),
    DomainRule("youtube.com", "youtube", _path_after_domain),
    DomainRule("twitter.com", "twitter", _full_url),
    DomainRule("x.com", "twitter", _full_url),
]


def parse_user_info(text: str) -> Person:
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    person = Person()
    name_set = False

    for line in lines:
        if "://" not in line:
            if not name_set:
                parts = line.split(" ", 1)
                person.first_name = parts[0]
                person.last_name = parts[1] if len(parts) > 1 else ""
                name_set = True
            continue

        netloc = urlsplit(line).netloc.lower()
        matched_rule = next(
            (rule for rule in DOMAIN_RULES if rule.domain_substr in netloc), None
        )
        if matched_rule is not None:
            setattr(person, matched_rule.person_attr, matched_rule.extract(line))
        elif not person.website:
            person.website = line.split("://", 1)[-1]

    return person
```

- [ ] **Step 4: Run tests to verify they pass**

Run: `uv run pytest tests/models/test_parser.py -v`
Expected: `5 passed`

---

## Task 4: `SettingsModel` persistence wrapper

**Files:**
- Create: `src/autofill/models/settings_model.py`
- Test: `tests/models/test_settings_model.py`

- [ ] **Step 1: Write the failing test**

Uses an INI-backed `QSettings` pointed at a temp file so the test never touches the real Windows registry / user config.

```python
# tests/models/test_settings_model.py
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
```

- [ ] **Step 2: Run test to verify it fails**

Run: `uv run pytest tests/models/test_settings_model.py -v`
Expected: FAIL with `ModuleNotFoundError: No module named 'autofill.models.settings_model'`

- [ ] **Step 3: Write the implementation**

```python
# src/autofill/models/settings_model.py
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
```

- [ ] **Step 4: Run test to verify it passes**

Run: `uv run pytest tests/models/test_settings_model.py -v`
Expected: `2 passed`

---

## Task 5: `field_map.py` — `FieldSpec` / `FIELD_SPECS` registry

**Files:**
- Create: `src/autofill/automation/field_map.py`
- Test: `tests/automation/test_field_map.py`

- [ ] **Step 1: Write the failing test**

This test guards the scalability contract from the spec: every `person_attr` in `FIELD_SPECS` must be a real field on `Person`, so a typo when adding a new platform fails fast in tests instead of silently doing nothing at runtime.

```python
# tests/automation/test_field_map.py
import dataclasses

from autofill.automation.field_map import FIELD_SPECS
from autofill.models.person import Person


def test_every_field_spec_person_attr_exists_on_person():
    valid_attrs = {f.name for f in dataclasses.fields(Person)}
    for spec in FIELD_SPECS:
        assert spec.person_attr in valid_attrs, f"{spec.person_attr} is not a Person field"


def test_password_is_mapped_to_both_password_fields():
    form_names = [spec.form_name for spec in FIELD_SPECS if spec.person_attr == "password"]
    assert form_names == ["password", "password_confirmation"]


def test_expected_form_names_present():
    form_names = {spec.form_name for spec in FIELD_SPECS}
    assert form_names == {
        "first_name",
        "last_name",
        "email",
        "password",
        "password_confirmation",
        "website",
        "instagram",
        "tiktok",
        "facebook",
        "twitter",
        "youtube",
    }
```

- [ ] **Step 2: Run test to verify it fails**

Run: `uv run pytest tests/automation/test_field_map.py -v`
Expected: FAIL with `ModuleNotFoundError: No module named 'autofill.automation.field_map'`

- [ ] **Step 3: Write the implementation**

```python
# src/autofill/automation/field_map.py
from dataclasses import dataclass


@dataclass(frozen=True)
class FieldSpec:
    person_attr: str
    form_name: str


FIELD_SPECS: list[FieldSpec] = [
    FieldSpec("first_name", "first_name"),
    FieldSpec("last_name", "last_name"),
    FieldSpec("email", "email"),
    FieldSpec("password", "password"),
    FieldSpec("password", "password_confirmation"),
    FieldSpec("website", "website"),
    FieldSpec("instagram", "instagram"),
    FieldSpec("tiktok", "tiktok"),
    FieldSpec("facebook", "facebook"),
    FieldSpec("twitter", "twitter"),
    FieldSpec("youtube", "youtube"),
]
```

- [ ] **Step 4: Run test to verify it passes**

Run: `uv run pytest tests/automation/test_field_map.py -v`
Expected: `3 passed`

---

## Task 6: `form_filler.py` — pure `fill_form()` logic

**Files:**
- Create: `src/autofill/automation/form_filler.py`
- Test: `tests/automation/test_form_filler.py`

This is the field-filling logic, kept independent of any real Selenium driver so it can be unit tested with a fake driver/element pair.

- [ ] **Step 1: Write the failing tests**

```python
# tests/automation/test_form_filler.py
from autofill.automation.form_filler import fill_form
from autofill.models.person import Person


class FakeElement:
    def __init__(self, disabled=False, displayed=True):
        self.disabled = disabled
        self.displayed = displayed
        self.cleared = False
        self.sent_value = None

    def get_attribute(self, name):
        if name == "disabled":
            return "disabled" if self.disabled else None
        return None

    def is_displayed(self):
        return self.displayed

    def clear(self):
        self.cleared = True

    def send_keys(self, text):
        self.sent_value = text


class FakeDriver:
    def __init__(self, elements):
        self._elements = elements

    def find_element(self, by, value):
        from selenium.common.exceptions import NoSuchElementException

        if value not in self._elements:
            raise NoSuchElementException(value)
        return self._elements[value]


def test_fills_enabled_visible_fields():
    element = FakeElement()
    driver = FakeDriver({"first_name": element})
    person = Person(first_name="Stephanie")

    logs = fill_form(driver, person)

    assert element.cleared is True
    assert element.sent_value == "Stephanie"
    assert any("filled first_name" in line for line in logs)


def test_skips_disabled_field():
    element = FakeElement(disabled=True)
    driver = FakeDriver({"twitter": element})
    person = Person(twitter="https://x.com/itsglamzilla")

    logs = fill_form(driver, person)

    assert element.sent_value is None
    assert any("skipped twitter" in line for line in logs)


def test_skips_hidden_field():
    driver = FakeDriver({"website": FakeElement(displayed=False)})
    person = Person(website="janedoe.com")

    logs = fill_form(driver, person)

    assert any("skipped website" in line for line in logs)


def test_skips_missing_field_without_raising():
    driver = FakeDriver({})
    person = Person(instagram="glamzilla")

    logs = fill_form(driver, person)

    assert any("skipped instagram" in line for line in logs)


def test_empty_person_attr_is_not_sent_at_all():
    element = FakeElement()
    driver = FakeDriver({"instagram": element})
    person = Person()  # instagram == ""

    logs = fill_form(driver, person)

    assert element.sent_value is None
    assert not any("instagram" in line for line in logs)


def test_password_is_sent_to_both_password_fields():
    password_el = FakeElement()
    confirm_el = FakeElement()
    driver = FakeDriver({"password": password_el, "password_confirmation": confirm_el})
    person = Person(password="hunter2")

    fill_form(driver, person)

    assert password_el.sent_value == "hunter2"
    assert confirm_el.sent_value == "hunter2"
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `uv run pytest tests/automation/test_form_filler.py -v`
Expected: FAIL with `ModuleNotFoundError: No module named 'autofill.automation.form_filler'`

- [ ] **Step 3: Write the implementation**

```python
# src/autofill/automation/form_filler.py
from selenium.common.exceptions import NoSuchElementException
from selenium.webdriver.common.by import By

from autofill.automation.field_map import FIELD_SPECS
from autofill.models.person import Person


def fill_form(driver, person: Person) -> list[str]:
    logs: list[str] = []

    for spec in FIELD_SPECS:
        value = getattr(person, spec.person_attr)
        if not value:
            continue

        try:
            element = driver.find_element(By.NAME, spec.form_name)
        except NoSuchElementException:
            logs.append(f"skipped {spec.form_name}: field not found on this form")
            continue

        if element.get_attribute("disabled") or not element.is_displayed():
            logs.append(f"skipped {spec.form_name}: disabled/hidden on this form")
            continue

        element.clear()
        element.send_keys(value)
        logs.append(f"filled {spec.form_name}")

    return logs
```

- [ ] **Step 4: Run tests to verify they pass**

Run: `uv run pytest tests/automation/test_form_filler.py -v`
Expected: `6 passed`

---

## Task 7: `browser_worker.py` — `BrowserWorker` QThread

**Files:**
- Create: `src/autofill/automation/browser_worker.py`
- Test: `tests/automation/test_browser_worker.py`

The thread's `run()` is thin glue over `fill_form()`. The test monkeypatches `selenium.webdriver.Chrome` so no real browser launches, and calls `run()` directly (not `.start()`) to keep the test synchronous.

- [ ] **Step 1: Write the failing test**

```python
# tests/automation/test_browser_worker.py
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
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `uv run pytest tests/automation/test_browser_worker.py -v`
Expected: FAIL with `ModuleNotFoundError: No module named 'autofill.automation.browser_worker'`

- [ ] **Step 3: Write the implementation**

```python
# src/autofill/automation/browser_worker.py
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
```

- [ ] **Step 4: Run tests to verify they pass**

Run: `uv run pytest tests/automation/test_browser_worker.py -v`
Expected: `5 passed`

---

## Task 8: `main_window.py` — the view

**Files:**
- Create: `src/autofill/views/main_window.py`
- Test: `tests/views/test_main_window.py`

- [ ] **Step 1: Write the failing test**

```python
# tests/views/test_main_window.py
from PyQt6.QtCore import Qt

from autofill.views.main_window import MainWindow


def test_run_button_emits_run_requested_with_current_field_values(qtbot):
    window = MainWindow()
    qtbot.addWidget(window)

    window.email_input.setText("a@b.com")
    window.password_input.setText("hunter2")
    window.user_info_input.setPlainText("Jane Doe")
    window.urls_input.setPlainText("https://example.com/register")

    with qtbot.waitSignal(window.run_requested, timeout=1000) as blocker:
        qtbot.mouseClick(window.run_button, Qt.MouseButton.LeftButton)

    assert blocker.args == [
        "a@b.com",
        "hunter2",
        "Jane Doe",
        "https://example.com/register",
    ]


def test_password_input_is_masked(qtbot):
    window = MainWindow()
    qtbot.addWidget(window)
    assert window.password_input.echoMode() == window.password_input.EchoMode.Password


def test_append_log_adds_a_line(qtbot):
    window = MainWindow()
    qtbot.addWidget(window)
    window.append_log("hello")
    assert "hello" in window.log_output.toPlainText()


def test_set_running_disables_and_enables_run_button(qtbot):
    window = MainWindow()
    qtbot.addWidget(window)
    window.set_running(True)
    assert window.run_button.isEnabled() is False
    window.set_running(False)
    assert window.run_button.isEnabled() is True


def test_populate_fills_all_inputs(qtbot):
    window = MainWindow()
    qtbot.addWidget(window)
    window.populate(
        email="a@b.com",
        password="hunter2",
        urls_text="https://example.com/register",
        user_info_text="Jane Doe",
    )
    assert window.email_input.text() == "a@b.com"
    assert window.password_input.text() == "hunter2"
    assert window.urls_input.toPlainText() == "https://example.com/register"
    assert window.user_info_input.toPlainText() == "Jane Doe"
```

- [ ] **Step 2: Run test to verify it fails**

Run: `uv run pytest tests/views/test_main_window.py -v`
Expected: FAIL with `ModuleNotFoundError: No module named 'autofill.views.main_window'`

- [ ] **Step 3: Write the implementation**

```python
# src/autofill/views/main_window.py
from PyQt6.QtCore import pyqtSignal
from PyQt6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)


class MainWindow(QWidget):
    run_requested = pyqtSignal(str, str, str, str)  # email, password, user_info_text, urls_text

    def __init__(self):
        super().__init__()
        self.setWindowTitle("UpPromote Auto-Filler")

        self.email_input = QLineEdit()
        self.password_input = QLineEdit()
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.user_info_input = QTextEdit()
        self.urls_input = QTextEdit()
        self.run_button = QPushButton("Run")
        self.log_output = QTextEdit()
        self.log_output.setReadOnly(True)

        credentials_row = QHBoxLayout()
        credentials_row.addWidget(QLabel("Email:"))
        credentials_row.addWidget(self.email_input)
        credentials_row.addWidget(QLabel("Password:"))
        credentials_row.addWidget(self.password_input)

        layout = QVBoxLayout()
        layout.addLayout(credentials_row)
        layout.addWidget(QLabel("User info (name + social links):"))
        layout.addWidget(self.user_info_input)
        layout.addWidget(QLabel("Registration URLs (one per line):"))
        layout.addWidget(self.urls_input)
        layout.addWidget(self.run_button)
        layout.addWidget(QLabel("Log:"))
        layout.addWidget(self.log_output)
        self.setLayout(layout)

        self.run_button.clicked.connect(self._on_run_clicked)

    def _on_run_clicked(self) -> None:
        self.run_requested.emit(
            self.email_input.text(),
            self.password_input.text(),
            self.user_info_input.toPlainText(),
            self.urls_input.toPlainText(),
        )

    def append_log(self, line: str) -> None:
        self.log_output.append(line)

    def set_running(self, running: bool) -> None:
        self.run_button.setEnabled(not running)

    def populate(self, email: str, password: str, urls_text: str, user_info_text: str) -> None:
        self.email_input.setText(email)
        self.password_input.setText(password)
        self.urls_input.setPlainText(urls_text)
        self.user_info_input.setPlainText(user_info_text)
```

- [ ] **Step 4: Run tests to verify they pass**

Run: `uv run pytest tests/views/test_main_window.py -v`
Expected: `5 passed`

---

## Task 9: `app_controller.py` — wiring the MVC together

**Files:**
- Create: `src/autofill/controllers/app_controller.py`
- Test: `tests/controllers/test_app_controller.py`

The test injects a fake `worker_factory` returning a `FakeWorker` (a real `QThread` subclass with the same `log`/`finished_all` signals) so no Selenium/Chrome is involved.

- [ ] **Step 1: Write the failing test**

```python
# tests/controllers/test_app_controller.py
from PyQt6.QtCore import QSettings, QThread, pyqtSignal

from autofill.controllers.app_controller import AppController
from autofill.models.settings_model import SettingsModel
from autofill.views.main_window import MainWindow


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
    view = MainWindow()
    qtbot.addWidget(view)
    settings_model = _make_settings_model(tmp_path)
    FakeWorker.last_instance = None

    AppController(view, settings_model, worker_factory=FakeWorker)

    view.run_requested.emit("", "", "", "")

    assert "required" in view.log_output.toPlainText()
    assert FakeWorker.last_instance is None


def test_run_requested_with_valid_fields_builds_person_and_starts_worker(qtbot, tmp_path):
    view = MainWindow()
    qtbot.addWidget(view)
    settings_model = _make_settings_model(tmp_path)
    FakeWorker.last_instance = None

    AppController(view, settings_model, worker_factory=FakeWorker)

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
    assert "Stephanie" in view.log_output.toPlainText()


def test_run_requested_saves_settings(qtbot, tmp_path):
    view = MainWindow()
    qtbot.addWidget(view)
    settings_model = _make_settings_model(tmp_path)

    AppController(view, settings_model, worker_factory=FakeWorker)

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

    view = MainWindow()
    qtbot.addWidget(view)
    AppController(view, settings_model, worker_factory=FakeWorker)

    assert view.email_input.text() == "saved@b.com"
    assert view.urls_input.toPlainText() == "https://saved.example/register"
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `uv run pytest tests/controllers/test_app_controller.py -v`
Expected: FAIL with `ModuleNotFoundError: No module named 'autofill.controllers.app_controller'`

- [ ] **Step 3: Write the implementation**

```python
# src/autofill/controllers/app_controller.py
from autofill.automation.browser_worker import BrowserWorker
from autofill.models.parser import parse_user_info
from autofill.models.settings_model import SettingsModel
from autofill.views.main_window import MainWindow


class AppController:
    def __init__(
        self,
        view: MainWindow,
        settings_model: SettingsModel,
        worker_factory=BrowserWorker,
    ):
        self.view = view
        self.settings_model = settings_model
        self._worker_factory = worker_factory
        self._worker = None

        view.populate(**settings_model.load())
        view.run_requested.connect(self._on_run_requested)

    def _on_run_requested(
        self, email: str, password: str, user_info_text: str, urls_text: str
    ) -> None:
        if not (email.strip() and password.strip() and user_info_text.strip() and urls_text.strip()):
            self.view.append_log("Error: email, password, user info, and urls are all required")
            return

        self.settings_model.save(
            email=email,
            password=password,
            urls_text=urls_text,
            user_info_text=user_info_text,
        )

        person = parse_user_info(user_info_text)
        person.email = email
        person.password = password

        urls = [line.strip() for line in urls_text.splitlines() if line.strip()]

        self.view.append_log(
            f"Parsed: {person.first_name} {person.last_name} | "
            f"instagram={person.instagram or '-'} tiktok={person.tiktok or '-'} "
            f"facebook={person.facebook or '-'} youtube={person.youtube or '-'} "
            f"twitter={person.twitter or '-'} website={person.website or '-'}"
        )

        self.view.set_running(True)
        self._worker = self._worker_factory(person, urls)
        self._worker.log.connect(self.view.append_log)
        self._worker.finished_all.connect(lambda: self.view.set_running(False))
        self._worker.start()
```

- [ ] **Step 4: Run tests to verify they pass**

Run: `uv run pytest tests/controllers/test_app_controller.py -v`
Expected: `4 passed`

---

## Task 10: `main.py` entry point

**Files:**
- Create: `src/autofill/main.py`
- Modify: `pyproject.toml` (add a console script entry point)

- [ ] **Step 1: Write `main.py`**

```python
# src/autofill/main.py
import sys

from PyQt6.QtCore import QSettings
from PyQt6.QtWidgets import QApplication

from autofill.controllers.app_controller import AppController
from autofill.models.settings_model import SettingsModel
from autofill.views.main_window import MainWindow


def main() -> None:
    app = QApplication(sys.argv)
    view = MainWindow()
    settings_model = SettingsModel(QSettings("AutoFill", "UpPromoteFiller"))
    AppController(view, settings_model)
    view.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
```

- [ ] **Step 2: Add a console script entry point**

Open `pyproject.toml` and add (creating the `[project.scripts]` table if it doesn't already exist from `uv init`):

```toml
[project.scripts]
autofill = "autofill.main:main"
```

- [ ] **Step 3: Verify the app launches**

Run:
```bash
uv run autofill
```
Expected: a window titled "UpPromote Auto-Filler" opens with the email/password row, the two textareas, the Run button, and the log panel. Close the window to exit.

---

## Task 11: Full test suite sanity check

**Files:** none (verification only)

- [ ] **Step 1: Run the entire test suite**

Run: `uv run pytest -v`
Expected: all tests from Tasks 2–9 pass (`~25 passed`), no errors or warnings about missing `QApplication` (pytest-qt provides one automatically).

---

## Task 12: Manual end-to-end verification against the real form

**Files:** none (manual verification only — this is the step referenced by the spec's "Testing" section and by the verification-before-completion skill)

- [ ] **Step 1: Launch the app**

Run: `uv run autofill`

- [ ] **Step 2: Paste the sample data and run**

In "User info", paste:
```
Stephanie Santana

https://www.instagram.com/glamzilla/
https://www.tiktok.com/@glamzilla
https://www.youtube.com/@GLAMZILLA
https://www.facebook.com/glamzilla
https://x.com/itsglamzilla
```
In "Registration URLs", paste:
```
https://af.uppromote.com/lanyspace/register
```
Fill in any email/password of your choice, click **Run**.

- [ ] **Step 3: Confirm in the opened Chrome tab**

Expected in the browser tab that opens:
- First Name = `Stephanie`, Last Name = `Santana`
- Email/Password/Confirm Password filled with what you typed
- Instagram = `glamzilla`, TikTok = `glamzilla`, Facebook = `https://www.facebook.com/glamzilla`, YouTube = `@GLAMZILLA`
- Twitter field is untouched (it's disabled on this store) and the app's Log panel shows a `skipped twitter: disabled/hidden on this form` line
- The browser is **not** submitted and **not** closed by the app — do this manually.

- [ ] **Step 4: Confirm the Log panel**

Expected: a `Parsed: Stephanie Santana | ...` line, an `Opened https://af.uppromote.com/lanyspace/register` line, one `filled <field>` line per field that was actually filled, and the `skipped twitter...` line. The Run button is re-enabled once the tab finishes processing.
