from typing import Literal

from app.schemas.donor import DonorOut


class MatchOut(DonorOut):
    display_name: str
    match_type: Literal["EXACT", "COMPATIBLE"]
    eligibility_review_required: bool
