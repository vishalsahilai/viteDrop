from app.core.constants import Role


def test_request_response_lifecycle(client, workflow):
    hospital, donor, request = workflow
    path = "/api/v1/requests/" + request["id"]
    assert (
        client.post(path + "/respond", headers=donor["headers"], json={"response": "ACCEPTED"}).json()[
            "data"
        ]["request"]["status"]
        == "DONOR_FOUND"
    )
    assert (
        client.post(path + "/respond", headers=donor["headers"], json={"response": "ACCEPTED"}).status_code
        == 409
    )
    assert client.get(path + "/progress", headers=hospital["headers"]).json()["data"]["units_received"] == 0
    assert (
        client.post(path + "/respond", headers=donor["headers"], json={"response": "DECLINED"}).json()[
            "data"
        ]["request"]["status"]
        == "OPEN"
    )
    assert (
        client.post(
            path + "/cancel", headers=hospital["headers"], json={"reason": "No longer needed"}
        ).json()["data"]["status"]
        == "CANCELLED"
    )
    assert (
        client.post(path + "/respond", headers=donor["headers"], json={"response": "ACCEPTED"}).status_code
        == 409
    )


def test_request_validation_and_filters(client, factory, request_body):
    hospital = factory(Role.HOSPITAL)
    for value in (0, -1, 101):
        assert (
            client.post(
                "/api/v1/requests",
                headers=hospital["headers"],
                json={**request_body, "units_required": value},
            ).status_code
            == 422
        )
    for urgency in ("NORMAL", "HIGH", "CRITICAL"):
        assert (
            client.post(
                "/api/v1/requests", headers=hospital["headers"], json={**request_body, "urgency": urgency}
            ).status_code
            == 201
        )
    response = client.get("/api/v1/requests", headers=hospital["headers"]).json()["data"]
    assert [r["urgency"] for r in response["items"]] == ["CRITICAL", "HIGH", "NORMAL"]
    assert (
        client.get("/api/v1/requests?city=karachi&urgency=HIGH", headers=hospital["headers"]).json()["data"][
            "total"
        ]
        == 1
    )
    assert client.get("/api/v1/requests?page=0", headers=hospital["headers"]).status_code == 422
    admin = factory(Role.ADMIN)
    assert client.post("/api/v1/requests", headers=admin["headers"], json=request_body).status_code == 422


def test_conflicting_commitment_and_incompatible(client, workflow, factory, request_body):
    hospital, donor, request = workflow
    other = client.post(
        "/api/v1/requests", headers=hospital["headers"], json={**request_body, "blood_group": "O-"}
    ).json()["data"]
    assert (
        client.post(
            "/api/v1/requests/" + request["id"] + "/respond",
            headers=donor["headers"],
            json={"response": "ACCEPTED"},
        ).status_code
        == 200
    )
    assert (
        client.post(
            "/api/v1/requests/" + other["id"] + "/respond",
            headers=donor["headers"],
            json={"response": "ACCEPTED"},
        ).status_code
        == 409
    )
    wrong = factory(group="AB+")
    assert (
        client.post(
            "/api/v1/requests/" + other["id"] + "/respond",
            headers=wrong["headers"],
            json={"response": "ACCEPTED"},
        ).status_code
        == 409
    )
    unavailable = factory(available=False)
    assert (
        client.post(
            "/api/v1/requests/" + other["id"] + "/respond",
            headers=unavailable["headers"],
            json={"response": "DECLINED"},
        ).status_code
        == 200
    )


def test_concurrent_acceptance_allows_only_one_commitment(client, workflow, request_body):
    from concurrent.futures import ThreadPoolExecutor

    from fastapi.testclient import TestClient

    from app.main import app

    hospital, donor, first = workflow
    second = client.post("/api/v1/requests", headers=hospital["headers"], json=request_body).json()["data"]

    def accept(request_id):
        with TestClient(app) as concurrent_client:
            return concurrent_client.post(
                "/api/v1/requests/" + request_id + "/respond",
                headers=donor["headers"],
                json={"response": "ACCEPTED"},
            ).status_code

    with ThreadPoolExecutor(max_workers=2) as pool:
        assert sorted(pool.map(accept, [first["id"], second["id"]])) == [200, 409]


def test_committed_request_edit_safety(client, workflow):
    hospital, donor, request = workflow
    path = "/api/v1/requests/" + request["id"]
    response = client.post(path + "/respond", headers=donor["headers"], json={"response": "ACCEPTED"}).json()[
        "data"
    ]["response"]
    for patch in ({"blood_group": "O-"}, {"city": "Lahore"}, {"status": "FULFILLED"}):
        assert client.patch(path, headers=hospital["headers"], json=patch).status_code in (409, 422)
    client.post(path + "/confirm-donation", headers=hospital["headers"], json={"response_id": response["id"]})
    result = client.patch(path, headers=hospital["headers"], json={"units_required": 1})
    assert result.json()["data"]["status"] == "FULFILLED"
    assert client.patch(path, headers=hospital["headers"], json={"notes": "too late"}).status_code == 409
