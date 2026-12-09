# Notes
- **Live:** https://beep-rho.vercel.app/jobs?city=Pune&q=analyst (FastAPI on Vercel, `api/index.py`).
- **What broke:** city aliases matched only exact case; `min_years` took the last number ("0-2 yrs" counted as 2); `dedupe` was case-sensitive and ignored `?utm_source=` copies.
- **What I changed:**
  - Fixed all three. Dedupe now ignores case, spacing, city aliases and tracking params, which removes exactly the 25 planted copies (J301–J325). The feed has 206 posts.
  - Hardened against odd input: `None` or missing fields, "International" no longer matching "intern", and `load()` working from any directory.
  - Added `search()` and `GET /jobs` (`city`, `q`, optional `fresher_only`), newest first, plus HTTP tests that skip when FastAPI isn't installed.
- **Thrown away:**
  - Deduping on company + title + city alone. It drops 42 real fresher posts (206 → 164), because about 56 groups share those three fields but have different URLs and experience levels.
  - Filtering "Senior" titles marked Fresher (the spec judges posts by experience), plus pagination and a database.
