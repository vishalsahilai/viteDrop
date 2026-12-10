"""Exercise the running server using newly created fictional demo records."""

from uuid import uuid4

import httpx

from app.core.config import get_settings


def run():
    config = get_settings()
    if config.app_env == "production" or not config.seed_demo_data:
        raise RuntimeError("Smoke tests require an explicit non-production demo environment")
    with httpx.Client(base_url="http://localhost:8000", timeout=20) as client:

        def call(method, path, **kwargs):
            response = client.request(method, path, **kwargs)
            response.raise_for_status()
            return response.json()["data"]

        assert call("GET", "/health/ready")["status"] == "ready"

        def login(email, password):
            data = call("POST", "/api/v1/auth/login", json={"email": email, "password": password})
            return {"Authorization": "Bearer " + data["access_token"]}

        admin = login(config.seed_admin_email, config.seed_admin_password)
        suffix = uuid4().hex[:12]
        shared = {
            "full_name": "Fictional Smoke Account",
            "password": config.demo_password,
            "city": "Karachi",
            "area": "Demo Area",
            "contact_number": "+00000000000",
        }
        hospital_email, donor_email = f"smoke-h-{suffix}@example.com", f"smoke-d-{suffix}@example.com"
        call(
            "POST",
            "/api/v1/auth/register/hospital",
            json={
                **shared,
                "email": hospital_email,
                "hospital_name": "Fictional Smoke Hospital",
                "address": "Demo Campus",
            },
        )
        hospital = login(hospital_email, config.demo_password)
        profile = call("GET", "/api/v1/hospitals/me", headers=hospital)
        call(
            "PATCH",
            "/api/v1/admin/hospitals/" + profile["id"] + "/verification",
            headers=admin,
            json={"verification_status": "VERIFIED"},
        )
        call(
            "POST", "/api/v1/auth/register/donor", json={**shared, "email": donor_email, "blood_group": "O-"}
        )
        donor = login(donor_email, config.demo_password)
        request = call(
            "POST",
            "/api/v1/requests",
            headers=hospital,
            json={
                "blood_group": "A+",
                "units_required": 1,
                "city": "Karachi",
                "area": "Demo Area",
                "urgency": "CRITICAL",
                "contact_number": "+00000000000",
                "notes": "Fictional smoke test",
            },
        )
        path = "/api/v1/requests/" + request["id"]
        matches = call("GET", path + "/matches", headers=hospital)
        assert matches["total"] > 0
        response = call("POST", path + "/respond", headers=donor, json={"response": "ACCEPTED"})
        assert response["progress"]["units_received"] == 0
        confirmed = call(
            "POST",
            path + "/confirm-donation",
            headers=hospital,
            json={"response_id": response["response"]["id"]},
        )
        assert confirmed["progress"]["status"] == "FULFILLED"
        assert call("GET", "/api/v1/donations/me", headers=donor)["total"] == 1
        assert call("GET", "/api/v1/notifications", headers=donor)["total"] > 0
        session = call("POST", "/api/v1/chat/sessions", headers=donor, json={})
        chat = call(
            "POST",
            "/api/v1/chat/sessions/" + session["id"] + "/messages",
            headers=donor,
            json={"message": "What is my availability?"},
        )
        assert chat["structured_results"][0]["data"]["is_available"] is False
        assert call("GET", "/api/v1/admin/stats", headers=admin)["donations"]["units"] > 0
        print(
            "Smoke test passed: registration, verification, matching, acceptance, confirmation, progress, history, notifications, chatbot, statistics."
        )
        print("Fictional smoke records retained for persistence checks; no existing records deleted.")


if __name__ == "__main__":
    run()
