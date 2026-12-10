from datetime import date, datetime, timezone


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


def validate_past_date(value: date | None) -> date | None:
    if value and value > utcnow().date():
        raise ValueError("Last donation date cannot be in the future")
    return value
