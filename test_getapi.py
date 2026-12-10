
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


def test_get_single_post(call):
    r, secs = call("GET", "/posts/1")
    assert r.status_code == 200
    assert secs < MAX_SECONDS
    assert "application/json" in r.headers["Content-Type"]
    data = r.json()
    assert data["id"] == 1
    for field in ("userId", "id", "title", "body"):
        assert field in data


def test_get_all_posts(call):
    r, secs = call("GET", "/posts")
    assert r.status_code == 200
    assert secs < MAX_SECONDS
    data = r.json()
    assert len(data) == 500


def test_filter_posts_by_user(call):
    r, secs = call("GET", "/posts?userId=1")
    assert r.status_code == 200
    assert secs < MAX_SECONDS
    data = r.json()
    for post in data:
        assert post["userId"] == 1


def test_get_user_has_valid_email(call):
    r, secs = call("GET", "/users/1")
    assert r.status_code == 200
    assert secs < MAX_SECONDS
    data = r.json()
    assert "@" in data["email"]


def test_post_author_exists(call):
    r, secs = call("GET", "/posts/1")
    assert r.status_code == 200
    data = r.json()
    user_id = data["userId"]
    r, secs = call("GET", f"/users/{user_id}")
    assert r.status_code == 200
    assert r.json()["id"] == user_id


def test_post_that_does_not_exist_returns_404(call):
    r, secs = call("GET", "/posts/9999")
    assert r.status_code == 404
