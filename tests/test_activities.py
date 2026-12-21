import pytest
from fastapi.testclient import TestClient

import src.app as app_module


@pytest.fixture
def activity_data(monkeypatch):
    data = {
        "Test Club": {
            "description": "A club for testing",
            "schedule": "Fridays",
            "max_participants": 10,
            "participants": ["existing@example.com"],
        }
    }
    monkeypatch.setattr(app_module, "activities", data)
    return data


@pytest.fixture
def client(activity_data):
    with TestClient(app_module.app) as test_client:
        yield test_client


def test_root_redirects_to_static_index(client):
    # Act
    response = client.get("/", follow_redirects=False)

    # Assert
    assert response.status_code == 307
    assert response.headers["location"] == "/static/index.html"


def test_get_activities_returns_activity_details(client, activity_data):
    # Act
    response = client.get("/activities")

    # Assert
    assert response.status_code == 200
    assert response.json() == activity_data


def test_signup_adds_participant_and_updates_activity(client):
    # Arrange
    email = "new.student@example.com"

    # Act
    response = client.post("/activities/Test%20Club/signup", params={"email": email})

    # Assert
    assert response.status_code == 200
    assert response.json() == {"message": f"Signed up {email} for Test Club"}
    assert client.get("/activities").json()["Test Club"]["participants"] == [
        "existing@example.com",
        email,
    ]


def test_signup_rejects_duplicate_without_changing_participants(client):
    # Arrange
    email = "existing@example.com"

    # Act
    response = client.post("/activities/Test%20Club/signup", params={"email": email})

    # Assert
    assert response.status_code == 400
    assert response.json() == {"detail": "Student already signed up for this activity"}
    assert client.get("/activities").json()["Test Club"]["participants"] == [email]


def test_signup_rejects_missing_activity(client, activity_data):
    # Arrange
    email = "new.student@example.com"

    # Act
    response = client.post("/activities/Missing%20Club/signup", params={"email": email})

    # Assert
    assert response.status_code == 404
    assert response.json() == {"detail": "Activity not found"}
    assert activity_data["Test Club"]["participants"] == ["existing@example.com"]


@pytest.mark.parametrize("method", ["POST", "DELETE"])
def test_signup_and_unregister_require_email(client, activity_data, method):
    # Act
    response = client.request(method, "/activities/Test%20Club/signup")

    # Assert
    assert response.status_code == 422
    assert activity_data["Test Club"]["participants"] == ["existing@example.com"]
