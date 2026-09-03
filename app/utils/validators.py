import re


PHONE_REGEX = re.compile(r"^\+998\d{9}$")


def is_valid_phone(phone: str) -> bool:
    """Validate Uzbekistan phone number format: +998XXXXXXXXX"""
    cleaned = phone.replace(" ", "").replace("-", "").replace(")", "").replace("(", "")
    return bool(PHONE_REGEX.match(cleaned))


def normalize_phone(phone: str) -> str:
    """Strip spaces and dashes from phone number."""
    return phone.replace(" ", "").replace("-", "").replace(")", "").replace("(", "")


def is_valid_full_name(name: str) -> bool:
    """Full name must be 2–64 chars and contain at least two words."""
    name = name.strip()
    if not (2 <= len(name) <= 64):
        return False
    parts = name.split()
    return len(parts) >= 2
