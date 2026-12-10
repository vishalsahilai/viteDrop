from app.core.constants import Role


def test_hospital_registration_pending_and_verification(client, factory, request_body):
    payload = {
        "full_name": "Hospital Contact",
        "email": "hospital@example.com",
        "password": "StrongPass123!",
        "contact_number": "+923001234567",
        "city": "Karachi",
        "area": "Gulshan",
        "hospital_name": "Fictional Hospital",
        "address": "Demo Campus",
    }
    assert client.post("/api/v1/auth/register/hospital", json=payload).status_code == 201
    token = client.post(
        "/api/v1/auth/login", json={"email": payload["email"], "password": payload["password"]}
    ).json()["data"]["access_token"]
    headers = {"Authorization": "Bearer " + token}
    profile = client.get("/api/v1/hospitals/me", headers=headers).json()["data"]
    assert profile["verification_status"] == "PENDING"
    assert client.post("/api/v1/requests", headers=headers, json=request_body).status_code == 403
    assert client.get("/api/v1/donors/search?blood_group=A%2B", headers=headers).status_code == 403
    admin = factory(Role.ADMIN)
    assert (
        client.patch(
            "/api/v1/admin/hospitals/" + profile["id"] + "/verification",
            headers=admin["headers"],
            json={"verification_status": "VERIFIED"},
        ).status_code
        == 200
    )
    assert client.post("/api/v1/requests", headers=headers, json=request_body).status_code == 201
    assert (
        client.patch(
            "/api/v1/hospitals/me", headers=headers, json={"hospital_name": "Changed identity"}
        ).json()["data"]["verification_status"]
        == "PENDING"
    )
