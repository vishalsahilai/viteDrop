import re


def redact(text, actor=None):
    text = re.sub(r"[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}", "[email]", text)
    text = re.sub(r"(?<!\w)\+?\d[\d ()-]{7,}\d", "[number]", text)
    if actor:
        for value in (actor.full_name, actor.email):
            text = text.replace(value, "[private]")
    return text


def provider_summary(value):
    # Only nonidentifying metrics and educational results leave the backend.
    if isinstance(value, dict):
        allowed = {
            "total",
            "count",
            "units_required",
            "units_received",
            "units_remaining",
            "completion_percentage",
            "accepted_donors",
            "status",
            "compatible",
            "donor_groups",
            "recipient_group",
            "disclaimer",
            "help",
            "donors",
            "hospitals",
            "requests",
            "donations",
            "active",
            "available",
            "unavailable",
            "pending",
            "verified",
            "open",
            "donor_found",
            "fulfilled",
            "cancelled",
            "critical_active",
            "units",
        }
        return {k: provider_summary(v) for k, v in value.items() if k in allowed}
    if isinstance(value, list):
        return [provider_summary(v) for v in value[:20] if not isinstance(v, dict) or "id" not in v]
    return value
