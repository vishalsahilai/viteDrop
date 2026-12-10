from enum import StrEnum


class Role(StrEnum):
    DONOR = "DONOR"
    HOSPITAL = "HOSPITAL"
    ADMIN = "ADMIN"


class BloodGroup(StrEnum):
    A_POS = "A+"
    A_NEG = "A-"
    B_POS = "B+"
    B_NEG = "B-"
    AB_POS = "AB+"
    AB_NEG = "AB-"
    O_POS = "O+"
    O_NEG = "O-"


class Urgency(StrEnum):
    CRITICAL = "CRITICAL"
    HIGH = "HIGH"
    NORMAL = "NORMAL"


class RequestStatus(StrEnum):
    OPEN = "OPEN"
    DONOR_FOUND = "DONOR_FOUND"
    FULFILLED = "FULFILLED"
    CANCELLED = "CANCELLED"


class ResponseStatus(StrEnum):
    ACCEPTED = "ACCEPTED"
    DECLINED = "DECLINED"


class VerificationStatus(StrEnum):
    PENDING = "PENDING"
    VERIFIED = "VERIFIED"
    REJECTED = "REJECTED"


class NotificationType(StrEnum):
    EMERGENCY_REQUEST = "EMERGENCY_REQUEST"
    DONOR_RESPONSE = "DONOR_RESPONSE"
    DONATION_CONFIRMED = "DONATION_CONFIRMED"
    REQUEST_STATUS_CHANGED = "REQUEST_STATUS_CHANGED"
    HOSPITAL_VERIFIED = "HOSPITAL_VERIFIED"
    HOSPITAL_REJECTED = "HOSPITAL_REJECTED"
    SYSTEM = "SYSTEM"


ACTIVE_STATUSES = (RequestStatus.OPEN, RequestStatus.DONOR_FOUND)
