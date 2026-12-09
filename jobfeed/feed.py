"""Tiny job feed for freshers. Read data/jobs.json, clean it, and filter it."""
import json, re
from datetime import date
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit, parse_qsl, urlencode

CITY_ALIASES = {"bangalore": "Bengaluru", "gurgaon": "Gurugram", "delhi": "New Delhi", "navi mumbai": "Mumbai"}

REPO_ROOT = Path(__file__).resolve().parent.parent

def load(path="data/jobs.json"):
    """Read the jobs JSON. A relative path is tried from the current directory first,
    then from the repo root, so load() works from any working directory."""
    p = Path(path).expanduser()
    if not p.is_absolute() and not p.exists() and (REPO_ROOT / p).exists():
        p = REPO_ROOT / p
    with open(p, encoding="utf-8-sig") as f:
        return json.load(f)

def normalize_city(city):
    """Canonical city name. Aliases match case-insensitively; others are Title Cased."""
    if not isinstance(city, str):
        return city
    c = " ".join(city.split())
    return CITY_ALIASES.get(c.lower(), c.title())

def min_years(experience):
    """Smallest number of years a post accepts. 'Fresher'/'Internship' = 0."""
    if not isinstance(experience, str):
        return None
    e = experience.lower()
    if re.search(r"\b(?:freshers?|interns?|internships?)\b", e):
        return 0
    nums = re.findall(r"\d+", e)
    return min(int(n) for n in nums) if nums else None

def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years."""
    y = min_years(job.get("experience"))
    return y is not None and y <= 1

TRACKING_PARAMS = {"fbclid", "gclid", "ref"}

def canonical_url(url):
    """URL without tracking params (utm_*, fbclid, gclid, ref), fragment or trailing slash."""
    if not isinstance(url, str) or not url.strip():
        return ""
    try:
        parts = urlsplit(url.strip())
    except ValueError:
        return url.strip()
    query = sorted((k, v) for k, v in parse_qsl(parts.query, keep_blank_values=True)
                   if not k.lower().startswith("utm_") and k.lower() not in TRACKING_PARAMS)
    return urlunsplit((parts.scheme.lower(), parts.netloc.lower(),
                       parts.path.rstrip("/"), urlencode(query), ""))

def _text_key(s):
    return " ".join(s.split()).casefold() if isinstance(s, str) else ""

def dedupe(jobs):
    """Remove the same post listed twice: same company + title + city (ignoring case,
    spacing and city aliases) and same URL once tracking params are stripped. Posts
    that share company + title + city but have different URLs are different jobs and
    are kept. The first copy wins."""
    seen, out = set(), []
    for j in jobs:
        k = (_text_key(j.get("company")), _text_key(j.get("title")),
             _text_key(normalize_city(j.get("city"))), canonical_url(j.get("url")))
        if k not in seen:
            seen.add(k)
            out.append(j)
    return out

def fresher_feed(jobs):
    return [dict(j, city=normalize_city(j.get("city"))) for j in dedupe(jobs) if is_fresher(j)]

def search(jobs, city=None, role_contains=None, fresher_only=True):
    """Deduped jobs filtered by city (aliases and case ignored) and by a case-insensitive
    substring of the title, sorted newest first. Blank filters are ignored. With
    fresher_only=False, non-fresher posts are included too. The input is not modified."""
    if fresher_only:
        out = fresher_feed(jobs)
    else:
        out = [dict(j, city=normalize_city(j.get("city"))) for j in dedupe(jobs)]
    if isinstance(city, str) and city.strip():
        want = _text_key(normalize_city(city))
        out = [j for j in out if _text_key(j["city"]) == want]
    if isinstance(role_contains, str) and role_contains.strip():
        q = _text_key(role_contains)
        out = [j for j in out if q in _text_key(j.get("title"))]
    return sorted(out, key=_date_key, reverse=True)

def _date_key(job):
    """posted_on as a sortable number; missing or unparseable dates sort last."""
    try:
        y, m, d = (int(p) for p in str(job.get("posted_on")).strip()[:10].split("-"))
        return date(y, m, d).toordinal()
    except (TypeError, ValueError):
        return 0
