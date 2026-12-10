def test_notification_ownership_mark_and_delete(client, workflow, factory):
    _, donor, _ = workflow
    other = factory()
    notifications = client.get("/api/v1/notifications", headers=donor["headers"]).json()["data"]["items"]
    assert notifications
    path = "/api/v1/notifications/" + notifications[0]["id"]
    assert client.patch(path + "/read", headers=other["headers"]).status_code == 403
    assert client.delete(path, headers=other["headers"]).status_code == 403
    assert client.patch(path + "/read", headers=donor["headers"]).status_code == 200
    assert client.patch("/api/v1/notifications/read-all", headers=donor["headers"]).status_code == 200
    assert (
        client.get("/api/v1/notifications/unread-count", headers=donor["headers"]).json()["data"]["count"]
        == 0
    )
    result = client.delete(path, headers=donor["headers"])
    assert result.status_code == 204 and not result.content
