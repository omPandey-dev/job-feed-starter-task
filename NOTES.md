# Notes

**What broke (Issue #1)**
- `normalize_city` matched aliases case-sensitively → fixed with `c.lower()` lookup.
- `min_years` returned the *last* number ("0-2 yrs" → 2), so freshers were dropped → now returns `min()` of all numbers.
- `dedupe` key was case-sensitive → company/title/city now compared lower-cased.

**What I added**
- `search(jobs, city, role_contains, fresher_only=True)` in `jobfeed/feed.py` (cleans, filters, sorts newest-first).
- `app.py`: Flask serving `GET /jobs?city=&q=&fresher_only=` (JSON) and the page at `/`.
- `web/index.html`: mobile-first responsive table with city filter + search box.

**Discarded:** nothing from the data; port 5000 → 5050 (macOS AirPlay uses 5000).
