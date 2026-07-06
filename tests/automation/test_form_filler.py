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
