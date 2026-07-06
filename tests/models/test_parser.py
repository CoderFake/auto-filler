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
