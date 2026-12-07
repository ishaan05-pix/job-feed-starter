"""HTTP API for the fresher job feed.  Run locally:  uvicorn app:app --reload
Then open  http://127.0.0.1:8000/jobs?city=Pune&q=analyst  (interactive docs at /docs)."""
from pathlib import Path

from fastapi import FastAPI, Query
from fastapi.responses import FileResponse

from jobfeed.feed import load, search

DATA_PATH = Path(__file__).parent / "data" / "jobs.json"
JOBS = load(DATA_PATH)  # 325 posts: small enough to load once at startup

app = FastAPI(title="Fresher job feed")


@app.get("/", include_in_schema=False)
def page():
    """Mobile-first fresher feed page; it calls /jobs, so cleaning logic lives only in Python."""
    return FileResponse(Path(__file__).parent / "static" / "index.html")


@app.get("/jobs")
def get_jobs(
    city: str | None = Query(None, description="City, e.g. Pune or bangalore (aliases handled)"),
    q: str | None = Query(None, description="Text to find in the job title, e.g. analyst"),
    fresher_only: bool = Query(True, description="Only posts open to 0-1 years experience"),
):
    """Jobs sorted newest first."""
    return search(JOBS, city=city, role_contains=q, fresher_only=fresher_only)
