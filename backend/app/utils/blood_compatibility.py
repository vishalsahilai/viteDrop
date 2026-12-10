from app.core.constants import BloodGroup

COMPATIBILITY = {
    "O-": ["O-"],
    "O+": ["O-", "O+"],
    "A-": ["O-", "A-"],
    "A+": ["O-", "O+", "A-", "A+"],
    "B-": ["O-", "B-"],
    "B+": ["O-", "O+", "B-", "B+"],
    "AB-": ["O-", "A-", "B-", "AB-"],
    "AB+": ["O-", "O+", "A-", "A+", "B-", "B+", "AB-", "AB+"],
}
DISCLAIMER = "Educational red-cell ABO/Rh matching only. Hospital screening and crossmatching are required; availability is not medical eligibility."


def compatible_groups(recipient: BloodGroup):
    return COMPATIBILITY[recipient]


def is_compatible(donor: BloodGroup, recipient: BloodGroup):
    return donor in compatible_groups(recipient)
