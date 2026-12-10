
import os
import time
import pytest
import requests

BASE_URL = os.getenv("API_URL", "https://jsonplaceholder.typicode.com")
MAX_SECONDS = 2.0

@pytest.fixture
def call():
    def _call(method, path, **kwargs):
        start = time.perf_counter()
        r = requests.request(method, BASE_URL + path, timeout=10, **kwargs)
        return r, time.perf_counter() - start
    return _call


def test_create_post(call):
    body = {
        "title": "My first API test",
        "body": "Created by pytest",
        "userId": 1
    }

    r, secs = call("POST", "/posts", json=body)
    assert r.status_code == 201

    data = r.json()
    assert data["title"] == body["title"]
    assert "id" in data


def test_update_post_put(call):
    body = {
        "id": 1,
        "title": "Updated title",
        "body": "Updated body",
        "userId": 1
    }

    r, secs = call("PUT", "/posts/1", json=body)
    assert r.status_code == 200
    assert r.json()["title"] == body["title"]


def test_update_post_patch(call):
    body = {
        "title": "Partially updated title"
    }

    r, secs = call("PATCH", "/posts/1", json=body)
    assert r.status_code == 200
    assert r.json()["title"] == body["title"]


def test_delete_post(call):
    r, secs = call("DELETE", "/posts/1")
    assert r.status_code == 200


def test_created_post_is_not_really_saved(call):
    body = {
        "title": "Temporary post",
        "body": "Test body",
        "userId": 1
    }

    r, secs = call("POST", "/posts", json=body)
    assert r.status_code == 201

    post_id = r.json()["id"]

    r, secs = call("GET", f"/posts/{post_id}")
    assert r.status_code == 404
