# job-feed-starter (practice repo for a hiring task)

A small Python job feed. `jobfeed/feed.py` cleans `data/jobs.json` (325 fictional posts) into a fresher-only feed,
served by a FastAPI app with a mobile-first page. See `ISSUE.md` for the task and `NOTES.md` for what changed.

**Live:** https://job-feed-starter-3nsv.onrender.com (page) · [API example](https://job-feed-starter-3nsv.onrender.com/jobs?city=Pune&q=analyst) · [API docs](https://job-feed-starter-3nsv.onrender.com/docs). Free tier: first load after idle can take ~30s.

## Run locally
```bash
pip install -r requirements.txt
python -m uvicorn app:app --reload
```
- Page: http://127.0.0.1:8000/
- API: http://127.0.0.1:8000/jobs?city=Pune&q=analyst
- API docs: http://127.0.0.1:8000/docs

## API
`GET /jobs`: JSON list, newest first (`posted_on`).

| param | default | meaning |
|---|---|---|
| `city` | all | city name; case and aliases handled (`bangalore` -> Bengaluru) |
| `q` | all | text in the job title, case-insensitive |
| `fresher_only` | `true` | only posts open to 0-1 years; `false` = all (still deduped) |

## Tests
```bash
pip install -r requirements-dev.txt
python -m pytest -q
```
