from concurrent.futures import ThreadPoolExecutor

from fastapi.testclient import TestClient

from app.main import app


def test_confirmation_and_progress(client, workflow, factory):
    hospital, donor, request = workflow
    path = "/api/v1/requests/" + request["id"]
    first = client.post(path + "/respond", headers=donor["headers"], json={"response": "ACCEPTED"}).json()[
        "data"
    ]["response"]
    assert (
        client.post(
            path + "/confirm-donation", headers=donor["headers"], json={"response_id": first["id"]}
        ).status_code
        == 403
    )
    result = client.post(
        path + "/confirm-donation", headers=hospital["headers"], json={"response_id": first["id"]}
    )
    assert result.status_code == 200, result.text
    assert result.json()["data"]["progress"]["units_received"] == 1
    assert client.get("/api/v1/donors/me", headers=donor["headers"]).json()["data"]["is_available"] is False
    assert (
        client.post(
            path + "/confirm-donation", headers=hospital["headers"], json={"response_id": first["id"]}
        ).status_code
        == 409
    )
    assert (
        client.post(path + "/respond", headers=donor["headers"], json={"response": "DECLINED"}).status_code
        == 409
    )
    second = factory()
    accepted = client.post(
        path + "/respond", headers=second["headers"], json={"response": "ACCEPTED"}
    ).json()["data"]["response"]
    result = client.post(
        path + "/confirm-donation", headers=hospital["headers"], json={"response_id": accepted["id"]}
    ).json()["data"]
    assert result["progress"]["status"] == "FULFILLED"
    assert result["progress"]["completion_percentage"] == 100
    assert client.get("/api/v1/donations/me", headers=donor["headers"]).json()["data"]["total"] == 1


def test_concurrent_confirmation_cannot_overfill(client, workflow, factory):
    hospital, donor, request = workflow
    path = "/api/v1/requests/" + request["id"]
    client.patch(path, headers=hospital["headers"], json={"units_required": 1})
    donors = [donor, factory()]
    responses = [
        client.post(path + "/respond", headers=d["headers"], json={"response": "ACCEPTED"}).json()["data"][
            "response"
        ]["id"]
        for d in donors
    ]

    def confirm(response_id):
        with TestClient(app) as concurrent_client:
            return concurrent_client.post(
                path + "/confirm-donation", headers=hospital["headers"], json={"response_id": response_id}
            ).status_code

    with ThreadPoolExecutor(max_workers=2) as pool:
        assert sorted(pool.map(confirm, responses)) == [200, 409]
    assert client.get(path + "/progress", headers=hospital["headers"]).json()["data"]["units_received"] == 1
