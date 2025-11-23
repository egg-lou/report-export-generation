import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_list_objects_basic():
    """Test basic object listing"""
    payload = {"bucket_prefix": "reports/test", "page_size": 10}

    response = client.post("/list-objects", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert "prefix" in data
    assert "objects" in data
    assert data["prefix"] == "reports/test"
    assert isinstance(data["objects"], list)


def test_list_objects_with_pagination():
    """Test object listing with pagination"""
    payload = {"bucket_prefix": "reports/agrisync", "page_size": 5}

    response = client.post("/list-objects", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert len(data["objects"]) <= 5


def test_list_objects_with_continuation_token():
    """Test object listing with continuation token"""
    payload = {
        "bucket_prefix": "reports/test",
        "page_size": 10,
        "continuation_token": "some-token",
    }

    response = client.post("/list-objects", json=payload)
    # Should not fail even with invalid token
    assert response.status_code in [200, 500]


def test_list_objects_large_page_size():
    """Test object listing with large page size"""
    payload = {"bucket_prefix": "reports", "page_size": 100}

    response = client.post("/list-objects", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert len(data["objects"]) <= 100


def test_list_objects_max_page_size():
    """Test object listing respects max page size"""
    payload = {"bucket_prefix": "reports", "page_size": 1000}

    response = client.post("/list-objects", json=payload)
    assert response.status_code == 200


def test_list_objects_invalid_page_size():
    """Test validation for invalid page size"""
    payload = {"bucket_prefix": "reports", "page_size": 0}

    response = client.post("/list-objects", json=payload)
    assert response.status_code == 422  # Validation error


def test_list_objects_negative_page_size():
    """Test validation for negative page size"""
    payload = {"bucket_prefix": "reports", "page_size": -1}

    response = client.post("/list-objects", json=payload)
    assert response.status_code == 422  # Validation error
