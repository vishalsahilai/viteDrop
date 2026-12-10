from app.chatbot import tools
from app.core.constants import Role, VerificationStatus
from app.exceptions import AppError
from app.utils.response_utils import serialize

REGISTRY = {
    "check_blood_compatibility": (tools.Compatibility, tools.check_blood_compatibility, "public"),
    "get_compatible_donor_groups": (tools.Recipient, tools.get_compatible_donor_groups, "public"),
    "search_compatible_donors": (tools.Search, tools.search_compatible_donors, "hospital"),
    "get_emergency_requests": (tools.RequestFilter, tools.get_emergency_requests, "authenticated"),
    "get_request_status": (tools.RequestIdentity, tools.get_request_status, "authenticated"),
    "get_request_progress": (tools.RequestIdentity, tools.get_request_progress, "authenticated"),
    "get_my_donor_profile": (tools.Empty, tools.get_my_donor_profile, "donor"),
    "get_my_donation_history": (tools.Empty, tools.get_my_donation_history, "donor"),
    "get_my_donor_responses": (tools.Empty, tools.get_my_donor_responses, "donor"),
    "get_available_donor_count": (tools.Empty, tools.get_available_donor_count, "hospital"),
    "get_admin_statistics": (tools.Empty, tools.get_admin_statistics, "admin"),
    "get_application_help": (tools.Help, tools.get_application_help, "public"),
}


def allowed(scope, actor):
    if scope == "public":
        return True
    if not actor or not actor.is_active:
        return False
    if scope == "authenticated":
        return True
    if scope == "admin":
        return actor.role == Role.ADMIN
    if scope == "donor":
        return actor.role == Role.DONOR
    return actor.role == Role.ADMIN or (
        actor.role == Role.HOSPITAL and actor.hospital.verification_status == VerificationStatus.VERIFIED
    )


def definitions(actor):
    result = []
    for name, (schema, function, scope) in REGISTRY.items():
        if allowed(scope, actor):
            parameters = schema.model_json_schema()
            # Inline Pydantic definitions so providers receive standalone JSON schemas.
            defs = parameters.pop("$defs", {})

            def resolve(value):
                if isinstance(value, dict):
                    if "$ref" in value:
                        return resolve(defs[value["$ref"].split("/")[-1]])
                    return {k: resolve(v) for k, v in value.items() if k != "title"}
                if isinstance(value, list):
                    return [resolve(v) for v in value]
                return value

            result.append(
                {
                    "type": "function",
                    "function": {
                        "name": name,
                        "description": name.replace("_", " "),
                        "parameters": resolve(parameters),
                    },
                }
            )
    return result


def execute(db, actor, name, arguments):
    if name not in REGISTRY:
        raise AppError(400, "Unknown assistant tool")
    schema, function, scope = REGISTRY[name]
    if not allowed(scope, actor):
        raise AppError(403, "Tool is not authorized")
    validated = schema.model_validate(arguments)
    return serialize(function(db, actor, validated))
