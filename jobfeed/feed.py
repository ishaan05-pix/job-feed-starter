"""Tiny job feed for freshers. Read data/jobs.json, clean it, and filter it."""
import json, re
from urllib.parse import urlsplit, urlunsplit, parse_qsl, urlencode

CITY_ALIASES = {"bangalore": "Bengaluru", "gurgaon": "Gurugram", "delhi": "New Delhi", "navi mumbai": "Mumbai"}

def load(path="data/jobs.json"):
    with open(path) as f:
        return json.load(f)

def normalize_city(city):
    c = " ".join(city.split())  # trim + collapse inner spaces
    return CITY_ALIASES.get(c.lower(), c.title())

def min_years(experience):
    """Smallest number of years a post accepts. 'Fresher'/'Internship' = 0."""
    e = experience.lower()
    if "fresher" in e or "intern" in e:
        return 0
    nums = re.findall(r"\d+", e)
    return min(int(n) for n in nums) if nums else None

def clean_url(url):
    """Drop tracking params (utm_*, gclid, fbclid) and #fragment so the same post compares equal."""
    parts = urlsplit(url.strip())
    query = [(k, v) for k, v in parse_qsl(parts.query, keep_blank_values=True)
             if not k.lower().startswith("utm_") and k.lower() not in ("gclid", "fbclid")]
    return urlunsplit((parts.scheme, parts.netloc.lower(), parts.path, urlencode(query), ""))

def is_fresher(job):
    """A post is for freshers if it accepts 0 or 1 years."""
    y = min_years(job["experience"])
    return y is not None and y <= 1

def dedupe(jobs):
    """Remove the same post listed twice: same company + title + city (ignoring case),
    or the same URL once tracking params are stripped. Keeps the first one seen."""
    seen, out = set(), []
    for j in jobs:
        text_key = (" ".join(j["company"].lower().split()),
                    " ".join(j["title"].lower().split()),
                    normalize_city(j["city"]))
        keys = {("text", text_key)}
        if j.get("url"):
            keys.add(("url", clean_url(j["url"])))
        if not keys & seen:
            out.append(j)
        seen |= keys
    return out

def fresher_feed(jobs):
    return [dict(j, city=normalize_city(j["city"])) for j in dedupe(jobs) if is_fresher(j)]

def search(jobs, city=None, role_contains=None, fresher_only=True):
    """Clean the jobs, then filter by city (alias/case-insensitive) and by text in the title
    (case-insensitive). Empty filters are ignored. Newest first by posted_on (ties keep input order)."""
    if fresher_only:
        results = fresher_feed(jobs)
    else:
        results = [dict(j, city=normalize_city(j["city"])) for j in dedupe(jobs)]
    if city and city.strip():
        want = normalize_city(city)
        results = [j for j in results if j["city"] == want]
    if role_contains and role_contains.strip():
        needle = " ".join(role_contains.lower().split())
        results = [j for j in results if needle in " ".join(j["title"].lower().split())]
    return sorted(results, key=lambda j: j["posted_on"], reverse=True)
