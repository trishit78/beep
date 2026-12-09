# job-feed-starter (practice repo for a hiring task)

A small Python job feed. `jobfeed/feed.py` cleans `data/jobs.json` (325 fictional posts) into a fresher-only feed of 206 posts, and `api/index.py` serves it over HTTP. See `ISSUE.md` for the task and `NOTES.md` for what changed.

**Live API:** https://beep-rho.vercel.app/jobs?city=Pune&q=analyst

## Run the tests

```bash
pip install -r requirements-dev.txt
pytest -q
```

This runs 12 tests. With only `pip install pytest`, the 3 original tests still run and the HTTP tests are skipped.

## Run the API locally

```bash
uvicorn api.index:app --reload
curl 'http://127.0.0.1:8000/jobs?city=Pune&q=analyst'
```

## API

`GET /jobs` returns a JSON list of posts, newest first.

| Parameter | Meaning |
|---|---|
| `city` | City name; case and aliases are ignored (`bangalore` matches `Bengaluru`) |
| `q` (or `role_contains`) | Text to find in the job title, ignoring case |
| `fresher_only` | `true` by default; `false` includes posts that need more experience |

Blank parameters are ignored, and an unknown city returns `[]`. `GET /` returns a status message, and `/docs` has interactive API docs.

## Use it from Python

```python
from jobfeed.feed import load, search

jobs = load()
search(jobs, city="Pune", role_contains="analyst")  # same as GET /jobs?city=Pune&q=analyst
```

## Deploy

Vercel deploys every push to `main` with its FastAPI preset. `vercel.json` makes sure `data/jobs.json` is bundled, and `.python-version` pins Python 3.13.
