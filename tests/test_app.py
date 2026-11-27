import json

import pytest

from src.app import lambda_handler


class FakeTable:
    def __init__(self):
        self.items = {
            "INC-001": {
                "incidentID": "INC-001",
                "title": "API service unavailable",
                "severity": "HIGH",
                "status": "OPEN",
            }
        }

    def get_item(self, Key):
        item = self.items.get(Key["incidentID"])
        return {"Item": item} if item else {}

    def scan(self, Limit):
        return {"Items": list(self.items.values())[:Limit]}

    def put_item(self, Item, ConditionExpression):
        assert ConditionExpression == "attribute_not_exists(incidentID)"
        assert Item["incidentID"] not in self.items
        self.items[Item["incidentID"]] = Item.copy()
        return {}

    def update_item(self, **kwargs):
        incident_id = kwargs["Key"]["incidentID"]
        if incident_id not in self.items:
            raise ValueError("Incident not found")

        assert kwargs["ConditionExpression"] == "attribute_exists(incidentID)"
        status = kwargs["ExpressionAttributeValues"][":s"]
        self.items[incident_id]["status"] = status
        return {"Attributes": self.items[incident_id].copy()}


def make_event(method, path, body=None):
    event = {
        "rawPath": path,
        "requestContext": {"http": {"method": method}},
    }

    if body is not None:
        event["body"] = json.dumps(body)

    return event


def call_api(method, path, table=None, body=None):
    if table is None:
        table = FakeTable()

    result = lambda_handler(make_event(method, path, body), None, table)
    return result["statusCode"], json.loads(result["body"])


def test_health_check():
    code, data = call_api("GET", "/health")
    assert code == 200
    assert data["status"] == "healthy"
    assert data["service"] == "cloudops-api"


def test_list_incidents():
    code, data = call_api("GET", "/incidents")
    assert code == 200
    assert len(data["incidents"]) == 1


def test_get_existing_incident():
    code, data = call_api("GET", "/incidents/INC-001")
    assert code == 200
    assert data["incidentID"] == "INC-001"
    assert data["status"] == "OPEN"


def test_get_missing_incident():
    code, data = call_api("GET", "/incidents/INC-999")
    assert code == 404
    assert "error" in data


def test_create_incident():
    table = FakeTable()
    code, data = call_api(
        "POST",
        "/incidents",
        table,
        {"title": "database unavailable", "severity": "HIGH"},
    )
    assert code == 201
    assert data["status"] == "OPEN"
    assert data["severity"] == "HIGH"
    assert data["incidentID"] in table.items


def test_invalid_severity():
    code, data = call_api(
        "POST",
        "/incidents",
        body={"title": "test incident", "severity": "UNKNOWN"},
    )
    assert code == 400
    assert "error" in data


def test_empty_title():
    code, data = call_api(
        "POST",
        "/incidents",
        body={"title": "", "severity": "HIGH"},
    )
    assert code == 400
    assert "error" in data


def test_update_incident_status():
    table = FakeTable()
    code, data = call_api(
        "PATCH",
        "/incidents/INC-001",
        table,
        {"status": "RESOLVED"},
    )
    assert code == 200
    assert data["status"] == "RESOLVED"


def test_invalid_status():
    code, data = call_api(
        "PATCH",
        "/incidents/INC-001",
        body={"status": "INVALID"},
    )
    assert code == 400


def test_unknown_route():
    code, data = call_api("GET", "/unknown")
    assert code == 404
    assert "error" in data


def test_invalid_json():
    event = make_event("POST", "/incidents")
    event["body"] = "{invalid json}"
    result = lambda_handler(event, None, FakeTable())
    assert result["statusCode"] == 400


def test_duplicate_incident_id():
    table = FakeTable()
    with pytest.raises(AssertionError):
        table.put_item(
            Item={
                "incidentID": "INC-001",
                "title": "Duplicate incident",
            },
            ConditionExpression="attribute_not_exists(incidentID)",
        )

def test_ci_detects_failure():
    assert 1 == 2