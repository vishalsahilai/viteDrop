"""Reusable validation and location normalization."""

import re


def normalize_phone(value: str) -> str:
    clean = re.sub(r"[ ()-]", "", value)
    digits = clean.removeprefix("+")
    if not digits.isdigit() or not 7 <= len(digits) <= 15:
        raise ValueError("Contact number must contain 7 to 15 digits with optional leading +")
    return clean


def normalize_location(value: str) -> str:
    return value.strip().lower()
