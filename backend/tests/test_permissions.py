from app.core.constants import Role


def test_cross_hospital_and_admin_permissions(client, workflow, factory):
    hospital, donor, request = workflow
    other = factory(Role.HOSPITAL)
    path = "/api/v1/requests/" + request["id"]
    for suffix in ("", "/responses", "/progress", "/matches"):
        assert client.get(path + suffix, headers=other["headers"]).status_code == 403
    assert client.post(path + "/cancel", headers=other["headers"], json={"reason": "No"}).status_code == 403
    assert client.get("/api/v1/admin/stats", headers=donor["headers"]).status_code == 403
    assert (
        client.post(
            "/api/v1/requests",
            headers=donor["headers"],
            json={
                "blood_group": "O-",
                "units_required": 1,
                "city": "Karachi",
                "area": "Gulshan",
                "urgency": "HIGH",
                "contact_number": "+923001234567",
            },
        ).status_code
        == 403
    )
