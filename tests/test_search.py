from fastapi.testclient import TestClient

from app import app
from jobfeed.feed import search

JOBS = [
    {"id": "1", "company": "Acme", "title": "Data Analyst", "city": "PUNE", "experience": "0-2 yrs", "posted_on": "2026-11-10", "url": "https://x/1"},
    {"id": "2", "company": "Acme", "title": "DATA ANALYST", "city": "pune", "experience": "0-2 yrs", "posted_on": "2026-11-10", "url": "https://x/1?utm_source=feed"},
    {"id": "3", "company": "Beta", "title": "Business Analyst", "city": "Pune", "experience": "Fresher", "posted_on": "2026-11-20", "url": "https://x/3"},
    {"id": "4", "company": "Gamma", "title": "Data Analyst", "city": "bangalore", "experience": "Internship", "posted_on": "2026-11-15", "url": "https://x/4"},
    {"id": "5", "company": "Delta", "title": "Senior Analyst", "city": "Pune", "experience": "3-5 years", "posted_on": "2026-11-25", "url": "https://x/5"},
]

def ids(results):
    return [j["id"] for j in results]

def test_search_defaults_to_fresher_feed_newest_first():
    assert ids(search(JOBS)) == ["3", "4", "1"]

def test_search_city_is_case_and_alias_insensitive():
    assert ids(search(JOBS, city="pune")) == ["3", "1"]
    assert ids(search(JOBS, city="Bangalore")) == ["4"]
    assert ids(search(JOBS, city="Bengaluru")) == ["4"]

def test_search_role_contains_is_case_insensitive():
    assert ids(search(JOBS, role_contains="ANALYST")) == ["3", "4", "1"]
    assert ids(search(JOBS, city="Pune", role_contains="data")) == ["1"]

def test_search_fresher_only_false_includes_experienced():
    assert ids(search(JOBS, fresher_only=False)) == ["5", "3", "4", "1"]

def test_search_empty_filters_are_ignored_and_no_match_is_empty():
    assert ids(search(JOBS, city="", role_contains="  ")) == ["3", "4", "1"]
    assert search(JOBS, city="Chennai") == []

def test_home_page_is_served():
    r = TestClient(app).get("/")
    assert r.status_code == 200 and "text/html" in r.headers["content-type"]

def test_api_jobs_endpoint():
    client = TestClient(app)
    r = client.get("/jobs", params={"city": "Pune", "q": "analyst"})
    assert r.status_code == 200
    body = r.json()
    assert body and all(j["city"] == "Pune" and "analyst" in j["title"].lower() for j in body)
    dates = [j["posted_on"] for j in body]
    assert dates == sorted(dates, reverse=True)
