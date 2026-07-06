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
