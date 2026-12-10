# Matching engine

## Direction

Queries supply a **recipient** blood group and receive potential **donor** groups. Educational red-cell ABO/Rh table:

| Recipient | Donors |
|---|---|
| O- | O- |
| O+ | O-, O+ |
| A- | O-, A- |
| A+ | O-, O+, A-, A+ |
| B- | O-, B- |
| B+ | O-, O+, B-, B+ |
| AB- | O-, A-, B-, AB- |
| AB+ | all eight |

This is a preliminary red-cell search, not a whole-blood transfusion protocol or plasma compatibility rule. Hospitals must assess eligibility, screen and crossmatch. [American Society of Hematology reference](https://www.hematology.org/Resources/Patients/Blood-Basics/Blood-Banking-and-Donation/Blood-Safety-and-Matching).

## Search

`GET /api/v1/matching/donors?blood_group=A%2B&city=Karachi` requires a verified hospital or administrator. The equivalent `/donors/search` endpoint uses the same implementation. Encode `+` as `%2B` in URLs or let the HTTP client encode query parameters.

Database filters exclude inactive users and unconfirmed accepted commitments to active requests. Availability defaults to true; authorized callers may explicitly request unavailable donors. City and area compare normalized case-insensitively and match the entire string. Optional `name` is an authorized partial display-name search. `exact_match_only=true` excludes compatible alternatives.

Ranking is exact group first, optional `preferred_area` second, then creation time and UUID. `area` is a strict filter; `preferred_area` does not exclude other areas. The API does not calculate distances or claim donors are nearest.

`page` starts at 1, `page_size` defaults to 20 and is capped at 100. The result contains total count and deterministic pages; empty results return a successful empty collection. Each match includes ID, display name, blood group, location, availability, last donation date, contact number for authorized workflow users, match type and `eligibility_review_required=true`.

Request matching enforces request ownership, uses its blood group and city, and prefers its area. Donor notifications are generated from compatible available donors in the request city when a request is created. No medical eligibility exclusion is inferred solely from last donation date.
