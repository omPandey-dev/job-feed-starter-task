from jobfeed.feed import normalize_city, min_years, is_fresher, dedupe

def test_city_aliases_ignore_case():
    assert normalize_city("bangalore") == "Bengaluru"
    assert normalize_city("Bangalore") == "Bengaluru"
    assert normalize_city("PUNE") == "Pune"

def test_min_years_takes_the_lowest_number():
    assert min_years("0-2 yrs") == 0
    assert min_years("1-3 years") == 1
    assert min_years("5+ years") == 5

def test_dedupe_ignores_case_and_tracking_params():
    a = {"company": "Acme Labs", "title": "Data Analyst", "city": "Pune", "url": "https://x/1"}
    b = {"company": "Acme Labs", "title": "DATA ANALYST", "city": "pune", "url": "https://x/1?utm_source=feed"}
    assert len(dedupe([a, b])) == 1










# Backend: add search(jobs, city=None, role_contains=None, fresher_only=True) to jobfeed/feed.py and serve it as GET /jobs?city=Pune&q=analyst (any framework). Deploy it if you can.
#    - Frontend: build one mobile-first page that shows the fresher feed with a city filter and a search box, and deploy it (Vercel, Netlify, GitHub Pages...).
# 3. Write NOTES.md: what broke, what you changed, what you threw away (max 10 lines).