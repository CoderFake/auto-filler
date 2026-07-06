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
