"""HTTP checks for GET /jobs, using FastAPI's TestClient (no server needed).
Skipped, not failed, when fastapi or httpx2/httpx isn't installed, so a plain
`pip install pytest && pytest` still runs the other tests."""
import pytest

pytest.importorskip("fastapi")
try:
    from fastapi.testclient import TestClient
except RuntimeError:  # starlette raises this when neither httpx2 nor httpx is installed
    pytest.skip("needs httpx2 or httpx", allow_module_level=True)

from api.index import app, JOBS
from jobfeed.feed import search

client = TestClient(app)


def get_jobs(query=""):
    r = client.get("/jobs" + query)
    assert r.status_code == 200
    assert r.headers["content-type"].startswith("application/json")
    return r.json()


def test_index_responds():
    r = client.get("/")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


def test_pune_analyst():
    body = get_jobs("?city=Pune&q=analyst")
    assert [j["id"] for j in body] == ["J156"]
    assert all(j["city"] == "Pune" and "analyst" in j["title"].lower() for j in body)


def test_matches_search_and_is_newest_first():
    body = get_jobs()
    assert body == search(JOBS)
    assert len(body) == 206
    dates = [j["posted_on"] for j in body]
    assert dates == sorted(dates, reverse=True)


def test_city_alias_and_case():
    body = get_jobs("?city=bangalore")
    assert body and {j["city"] for j in body} == {"Bengaluru"}
    assert [j["id"] for j in get_jobs("?city=PUNE&q=ANALYST")] == ["J156"]


def test_role_contains_alias():
    assert [j["id"] for j in get_jobs("?city=Pune&role_contains=analyst")] == ["J156"]


def test_whitespace_q_falls_back_to_role_contains():
    assert [j["id"] for j in get_jobs("?city=Pune&q=%20&role_contains=analyst")] == ["J156"]


def test_fresher_only_false_includes_experienced_posts():
    body = get_jobs("?city=Pune&q=analyst&fresher_only=false")
    assert [j["id"] for j in body] == ["J156", "J018", "J227"]


def test_blank_filters_ignored_and_unknown_city_empty():
    assert len(get_jobs("?city=&q=")) == 206
    assert get_jobs("?city=Atlantis") == []


def test_trailing_slash_and_head():
    r = client.get("/jobs/", follow_redirects=False)
    assert r.status_code == 200
    assert client.head("/jobs").status_code == 200


def test_cors_header():
    r = client.get("/jobs", headers={"Origin": "https://example.org"})
    assert r.headers["access-control-allow-origin"] == "*"
