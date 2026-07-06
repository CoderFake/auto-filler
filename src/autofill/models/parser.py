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
