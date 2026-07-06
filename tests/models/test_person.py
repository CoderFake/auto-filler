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
