import copy

import pytest
from fastapi.testclient import TestClient

from src.app import app, activities

client = TestClient(app)


@pytest.fixture(autouse=True)
def reset_activities():
    original_activities = copy.deepcopy(activities)
    yield
    activities.clear()
    activities.update(copy.deepcopy(original_activities))


def test_get_activities_returns_activity_list():
    response = client.get("/activities")

    assert response.status_code == 200
    result = response.json()
    assert isinstance(result, dict)
    assert "Chess Club" in result
    assert "description" in result["Chess Club"]
    assert "participants" in result["Chess Club"]


def test_signup_for_activity_adds_participant():
    email = "teststudent@mergington.edu"

    response = client.post("/activities/Chess Club/signup", params={"email": email})

    assert response.status_code == 200
    assert email in activities["Chess Club"]["participants"]
    assert "Signed up" in response.json()["message"]


def test_signup_for_activity_duplicate_returns_400():
    email = "duplicate@mergington.edu"

    first_response = client.post("/activities/Chess Club/signup", params={"email": email})
    assert first_response.status_code == 200

    second_response = client.post("/activities/Chess Club/signup", params={"email": email})
    assert second_response.status_code == 400
    assert second_response.json()["detail"] == "Student is already signed up for this activity"


def test_remove_participant_from_activity():
    email = "michael@mergington.edu"

    response = client.delete("/activities/Chess Club/participants", params={"email": email})

    assert response.status_code == 200
    assert email not in activities["Chess Club"]["participants"]
    assert "Removed" in response.json()["message"]


def test_remove_missing_participant_returns_404():
    response = client.delete("/activities/Chess Club/participants", params={"email": "unknown@mergington.edu"})

    assert response.status_code == 404
    assert response.json()["detail"] == "Participant not found"


def test_signup_nonexistent_activity_returns_404():
    response = client.post("/activities/Nonexistent/signup", params={"email": "student@mergington.edu"})

    assert response.status_code == 404
    assert response.json()["detail"] == "Activity not found"
