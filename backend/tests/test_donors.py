from datetime import date, timedelta

from app.core.constants import Role


def test_profile_availability_and_ownership(client, factory):
    donor, other = factory(), factory()
    assert (
        client.patch(
            "/api/v1/donors/me/availability", headers=donor["headers"], json={"is_available": False}
        ).status_code
        == 200
    )
    assert client.get("/api/v1/donors/me", headers=donor["headers"]).json()["data"]["is_available"] is False
    assert client.get("/api/v1/donors/" + donor["profile_id"], headers=other["headers"]).status_code == 403
    assert client.get("/api/v1/donors/me", headers=factory(Role.HOSPITAL)["headers"]).status_code == 403
    for body in (
        {"last_donation_date": str(date.today() + timedelta(days=1))},
        {"city": " "},
        {"blood_group": "X+"},
        {"city": None},
        {"contact_number": "bad"},
    ):
        assert client.patch("/api/v1/donors/me", headers=donor["headers"], json=body).status_code == 422
    assert (
        client.patch(
            "/api/v1/donors/me",
            headers=donor["headers"],
            json={"last_donation_date": None, "area": "Clifton"},
        ).status_code
        == 200
    )


def test_committed_group_change_blocked(client, workflow):
    _, donor, request = workflow
    client.post(
        f"/api/v1/requests/{request['id']}/respond", headers=donor["headers"], json={"response": "ACCEPTED"}
    )
    assert (
        client.patch("/api/v1/donors/me", headers=donor["headers"], json={"blood_group": "A+"}).status_code
        == 409
    )
