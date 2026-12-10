from app.core.constants import Role, VerificationStatus
from app.exceptions import require


def role(user, *roles):
    require(user.role in roles)


def verified(user):
    role(user, Role.HOSPITAL, Role.ADMIN)
    if user.role == Role.HOSPITAL:
        require(
            user.hospital.verification_status == VerificationStatus.VERIFIED, "Hospital verification required"
        )


def owner(user, request):
    role(user, Role.HOSPITAL, Role.ADMIN)
    require(user.role == Role.ADMIN or request.hospital.user_id == user.id)
