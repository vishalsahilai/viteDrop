from app.core.constants import Role


def test_stats_status_and_last_admin(client, factory):
    admin, donor = factory(Role.ADMIN), factory()
    stats = client.get("/api/v1/admin/stats", headers=admin["headers"]).json()["data"]
    assert stats["donors"]["total"] == 1
    assert len(stats["availability_by_blood_group"]) == 8
    assert (
        client.patch(
            "/api/v1/admin/users/" + admin["id"] + "/status",
            headers=admin["headers"],
            json={"is_active": False},
        ).status_code
        == 409
    )
    assert (
        client.patch(
            "/api/v1/admin/users/" + donor["id"] + "/status",
            headers=admin["headers"],
            json={"is_active": False},
        ).status_code
        == 200
    )
    assert client.get("/api/v1/auth/me", headers=donor["headers"]).status_code == 401
    assert (
        client.get("/api/v1/admin/stats", headers=admin["headers"]).json()["data"]["donors"]["available"] == 0
    )
    assert client.get("/api/v1/admin/audit-logs", headers=admin["headers"]).json()["data"]["total"] == 1
