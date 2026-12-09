"""HTTP API for the fresher job feed: GET /jobs?city=Pune&q=analyst"""
import sys
from pathlib import Path
from typing import Optional

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))  # so `jobfeed` imports on Vercel

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from jobfeed.feed import load, search

JOBS = load()  # read once at startup

app = FastAPI(title="Fresher job feed")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["GET", "HEAD", "OPTIONS"])


@app.api_route("/", methods=["GET", "HEAD"])
def index():
    return {"status": "ok", "endpoint": "/jobs", "example": "/jobs?city=Pune&q=analyst"}


@app.api_route("/jobs", methods=["GET", "HEAD"])
@app.api_route("/jobs/", methods=["GET", "HEAD"], include_in_schema=False)
def jobs(city: Optional[str] = None, q: Optional[str] = None,
         role_contains: Optional[str] = None, fresher_only: bool = True):
    """Jobs filtered by city and a title search (`q`, alias `role_contains`), newest first."""
    role_query = (q or "").strip() or role_contains  # a blank or whitespace-only q falls back to the alias
    return search(JOBS, city=city, role_contains=role_query, fresher_only=fresher_only)
