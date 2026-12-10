import pytest

from app.core.constants import BloodGroup
from app.utils.blood_compatibility import is_compatible


@pytest.mark.parametrize("donor", list(BloodGroup))
@pytest.mark.parametrize("recipient", list(BloodGroup))
def test_all_64_pairs(donor, recipient):
    # Independent antigen-set oracle, rather than a copy of the implementation table.
    antigens = {"O": set(), "A": {"A"}, "B": {"B"}, "AB": {"A", "B"}}
    expected = antigens[donor[:-1]].issubset(antigens[recipient[:-1]]) and (
        donor[-1] == "-" or recipient[-1] == "+"
    )
    assert is_compatible(donor, recipient) == expected
