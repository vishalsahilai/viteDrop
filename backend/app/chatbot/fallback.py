import re

from app.core.constants import Role


def intent(message, actor):
    message = re.sub(
        r"\b(AB|A|B|O)[ -]*(positive|negative)\b",
        lambda m: m[1].upper() + ("+" if m[2].lower() == "positive" else "-"),
        message,
        flags=re.I,
    )
    text = message.lower()
    if any(
        term in text
        for term in (
            "bleeding",
            "unconscious",
            "medical emergency",
            "chest pain",
            "dying",
            "urgently",
            "urgent help",
        )
    ):
        return "get_application_help", {"topic": "emergency_guidelines.md"}
    groups = re.findall(r"(?<![A-Za-z])(AB|A|B|O)\s*([+-])", message, re.I)
    groups = [g.upper() + sign for g, sign in groups]
    if "find" in text or "search" in text:
        if groups:
            city = next(
                (
                    c
                    for c in ("Karachi", "Lahore", "Islamabad", "Hyderabad", "Rawalpindi")
                    if c.lower() in text
                ),
                None,
            )
            return "search_compatible_donors", {"recipient_group": groups[0], "city": city}
    if any(w in text for w in ("compatible", "compatibility", "blood group", "donate to")) and groups:
        if len(groups) >= 2:
            return "check_blood_compatibility", {"donor_group": groups[0], "recipient_group": groups[1]}
        return "get_compatible_donor_groups", {"recipient_group": groups[0]}
    request_id = re.search(r"\b[0-9a-f]{8}-[0-9a-f-]{27,}\b", text)
    if request_id and any(w in text for w in ("status", "progress", "units")):
        return "get_request_progress", {"request_id": request_id.group()}
    if any(w in text for w in ("statistics", "how many donors", "how many emergency", "dashboard")):
        return "get_admin_statistics", {}
    if "count" in text and "donor" in text:
        return "get_available_donor_count", {}
    if actor and actor.role == Role.DONOR:
        if any(w in text for w in ("availability", "profile", "last donation")):
            return "get_my_donor_profile", {}
        if "history" in text:
            return "get_my_donation_history", {}
        if "responses" in text:
            return "get_my_donor_responses", {}
    if "request" in text and any(w in text for w in ("list", "critical", "show", "any")):
        return "get_emergency_requests", {"urgency": "CRITICAL" if "critical" in text else None}
    return "get_application_help", {
        "topic": "faq.md" if "register" in text or "how" in text else "application_guide.md"
    }


def quick_reply(message, actor):
    text = message.strip().lower().rstrip(".!?")
    if text in {"hi", "hello", "hey", "salam", "assalamualaikum"}:
        return "Hi! How can I help?"
    if text in {"thanks", "thank you"}:
        return "You’re welcome!"
    if "my role" in text:
        return (
            f"You’re signed in as a {actor.role.value.lower()} user."
            if actor
            else "You’re browsing as a guest. Sign in to access your account."
        )
    return None


def reply(name, result, message=""):
    question = message.lower()
    if name == "get_compatible_donor_groups":
        return f"For recipient {result['recipient_group']}, initial compatible red-cell donor groups are {', '.join(result['donor_groups'])}. Hospital screening and crossmatching are required."
    if name == "check_blood_compatibility":
        return f"ABO/Rh red-cell compatibility: {'compatible' if result['compatible'] else 'incompatible'}. Hospital screening and crossmatching are required."
    if name == "get_application_help":
        if any(
            w in question
            for w in (
                "bleeding",
                "unconscious",
                "medical emergency",
                "chest pain",
                "dying",
                "urgently",
                "urgent help",
            )
        ):
            return "Contact a hospital or local emergency services immediately. vitaDrop cannot provide emergency medical care."
        if "register" in question:
            return "Open Register, choose Donor or Hospital, and complete your details. Hospital accounts need administrator verification."
        if "confirm" in question and "donation" in question:
            return "Open your hospital’s request, select an accepted donor response, and confirm one unit after the donation occurs."
        if "request" in question and any(w in question for w in ("create", "submit")):
            return "Verified hospitals can open Create request, enter the blood group, units and contact details, then submit."
        if "availability" in question:
            return "Open your donor dashboard or profile and update your availability."
        return "vitaDrop connects blood donors with hospitals and tracks emergency blood requests."
    if name == "get_request_progress":
        return f"Status: {result['status']}. Confirmed {result['units_received']} of {result['units_required']} units; {result['units_remaining']} remaining."
    if name == "get_my_donor_profile":
        return f"Your availability is {'available' if result['is_available'] else 'unavailable'}. Last recorded donation: {result['last_donation_date'] or 'none'}. Availability is not medical eligibility."
    if name == "get_admin_statistics":
        return f"There are {result['donors']['total']} registered donors and {result['requests']['fulfilled']} fulfilled requests."
    if name == "get_available_donor_count":
        return f"There are {result['count']} active available donors."
    if "total" in result:
        return f"Found {result['total']} matching records."
    return "Ask about blood compatibility, your account, or a specific blood request."
