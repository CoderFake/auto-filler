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
