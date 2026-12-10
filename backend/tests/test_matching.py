from app.core.constants import Role


def test_matching_rank_location_availability_and_privacy(client, factory):
    hospital = factory(Role.HOSPITAL)
    exact = factory(group="A+", area="Clifton")
    compatible = factory(group="O-", area="Gulshan")
    factory(group="B+")
    factory(group="A+", active=False)
    factory(group="A+", available=False)
    factory(group="A+", city="Lahore")
    response = client.get(
        "/api/v1/matching/donors",
        params={"blood_group": "A+", "city": " kArAcHi "},
        headers=hospital["headers"],
    )
    assert response.status_code == 200, response.text
    data = response.json()["data"]
    assert data["total"] == 2
    assert data["items"][0]["id"] == exact["profile_id"]
    assert data["items"][1]["id"] == compatible["profile_id"]
    assert "email" not in response.text and "password" not in response.text
    assert (
        client.get(
            "/api/v1/matching/donors",
            params={"blood_group": "A+", "area": "gulshan"},
            headers=hospital["headers"],
        ).json()["data"]["total"]
        == 2
    )  # Includes Lahore donor.
    assert (
        client.get(
            "/api/v1/matching/donors",
            params={"blood_group": "A+", "city": "Karachi", "exact_match_only": True},
            headers=hospital["headers"],
        ).json()["data"]["total"]
        == 1
    )
    assert (
        client.get(
            "/api/v1/matching/donors",
            params={"blood_group": "O-", "city": "Nowhere"},
            headers=hospital["headers"],
        ).json()["data"]["items"]
        == []
    )
