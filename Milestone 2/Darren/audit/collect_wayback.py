"""
collect_wayback.py  (step 1 of the audit: needs the internet)

Finds every archived copy of the TikTok Billboard Top 50 chart in the Wayback
Machine and downloads one copy per chart week into raw/.

Billboard discontinued the chart in March 2025, so archived snapshots are the
main surviving record of its weekly rankings.

Run from this folder, with the course virtual environment active:
    python collect_wayback.py            # list captures, then download
    python collect_wayback.py --test     # download only the first 3 pages
    python collect_wayback.py --refresh  # ask the Wayback Machine for the capture list again

Polite scraping:
  - an honest User-Agent with my contact email
  - a 5-second pause after every request
  - only 200 responses are saved
  - a 429 or 503 (server busy) means wait 60 seconds and try again, at most twice, then stop
  - the capture list is saved and reused, so a rerun does not ask for it again
  - downloads are cached, so a rerun never fetches the same page twice
"""

import csv
import re
import sys
import time
from datetime import date, datetime
from pathlib import Path

import requests

HERE = Path(__file__).parent
RAW = HERE / "raw"
DATA = HERE / "data"
HEADERS = {"User-Agent": "is310-course-scraper/1.0 (student project; hongjuj2@illinois.edu)"}
DELAY = 5
LAST_PROBLEM = {"reason": ""}  # why the most recent request failed, for the log
BUSY_WAIT = 60
BUSY_RETRIES = 2
CDX_API = "https://web.archive.org/cdx/search/cdx"
CHART_PATH = "billboard.com/charts/tiktok-billboard-top-50/"
DATED_URL = re.compile(r"/tiktok-billboard-top-50/(\d{4}-\d{2}-\d{2})")

# The chart ran from September 2023 to March 2025. Captures a few weeks outside
# that window are kept too, in case they show the first or last chart.
WINDOW_START = date(2023, 8, 26)
WINDOW_END = date(2025, 3, 29)


def get(url, params=None, timeout=60):
    """Request a URL politely. Returns the response, or None if it is not a 200."""
    for attempt in range(BUSY_RETRIES + 1):
        try:
            response = requests.get(url, params=params, headers=HEADERS, timeout=timeout)
        except requests.RequestException as error:
            print(f"  request failed: {error}")
            LAST_PROBLEM["reason"] = type(error).__name__
            time.sleep(DELAY)
            return None
        time.sleep(DELAY)
        if response.status_code not in (429, 503):
            break
        if attempt == BUSY_RETRIES:
            raise SystemExit(f"Wayback Machine returned {response.status_code} {BUSY_RETRIES + 1} times. "
                             "Stopping; run the same command again later and it will continue.")
        print(f"  Wayback Machine is busy ({response.status_code}); waiting {BUSY_WAIT} seconds")
        time.sleep(BUSY_WAIT)
    if response.status_code != 200:
        print(f"  HTTP {response.status_code} for {response.url}")
        LAST_PROBLEM["reason"] = f"HTTP {response.status_code}"
        return None
    return response


def list_captures():
    """Every 200 HTML capture under the chart's URL, at most one per day."""
    saved = DATA / "wayback_captures.csv"
    if saved.exists() and "--refresh" not in sys.argv:
        captures = list(csv.DictReader(saved.open(encoding="utf-8")))
        print(f"Using the saved capture list: {len(captures)} captures (--refresh to ask again)")
        return captures
    params = {
        "url": CHART_PATH,
        "matchType": "prefix",
        "output": "json",
        "fl": "timestamp,original,statuscode,mimetype",
        "filter": ["statuscode:200", "mimetype:text/html"],
        "collapse": "timestamp:8",
    }
    response = get(CDX_API, params=params, timeout=120)
    if response is None:
        raise SystemExit("Could not list captures.")
    rows = response.json()
    header, captures = rows[0], rows[1:]
    captures = [dict(zip(header, row)) for row in captures]

    for c in captures:
        match = DATED_URL.search(c["original"])
        c["dated_week"] = match.group(1) if match else ""
        c["capture_date"] = datetime.strptime(c["timestamp"][:8], "%Y%m%d").date().isoformat()

    with (DATA / "wayback_captures.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["timestamp", "capture_date", "original", "dated_week", "statuscode", "mimetype"])
        writer.writeheader()
        writer.writerows(captures)
    print(f"Found {len(captures)} captures ({sum(1 for c in captures if c['dated_week'])} with a chart date in the URL)")
    return captures


ALTERNATES = 3  # if a capture fails, try up to this many other captures of the same week


def choose_downloads(captures):
    """One capture per dated chart week, plus one undated capture per calendar week.
    Each key keeps a few other captures of the same week to fall back on."""
    chosen = {}
    for c in sorted(captures, key=lambda c: c["timestamp"]):
        if c["dated_week"]:
            key = ("dated", c["dated_week"])
        else:
            day = date.fromisoformat(c["capture_date"])
            if not (WINDOW_START <= day <= WINDOW_END):
                continue
            if c["original"].rstrip("/").split("/")[-1] != "tiktok-billboard-top-50":
                continue  # some other page under the chart path
            year, week, _ = day.isocalendar()
            key = ("undated", f"{year}-W{week:02d}")
        chosen.setdefault(key, []).append(c)
    return [(kind, label, cs[:ALTERNATES]) for (kind, label), cs in sorted(chosen.items())]


def main():
    RAW.mkdir(exist_ok=True)
    DATA.mkdir(exist_ok=True)
    downloads = choose_downloads(list_captures())
    if "--test" in sys.argv:
        downloads = downloads[:3]
    print(f"Downloading {len(downloads)} pages (about {len(downloads) * DELAY // 60 + 1} minutes)")

    log = []
    for number, (kind, label, candidates) in enumerate(downloads, start=1):
        existing = sorted(RAW.glob(f"{kind}_{label}_*.html"))
        c = candidates[0]
        path = existing[0] if existing else RAW / f"{kind}_{label}_{c['timestamp']}.html"
        status = "cached"
        if existing:
            c = next((x for x in candidates if x["timestamp"] in path.name), c)
        else:
            for tried, c in enumerate(candidates, start=1):
                path = RAW / f"{kind}_{label}_{c['timestamp']}.html"
                url = f"https://web.archive.org/web/{c['timestamp']}id_/{c['original']}"
                LAST_PROBLEM["reason"] = ""
                response = get(url)
                if response is not None:
                    path.write_text(response.text, encoding="utf-8")
                    status = "downloaded" if tried == 1 else f"downloaded (alternate capture {tried})"
                    break
                status = f"failed after {tried} capture(s): " + LAST_PROBLEM["reason"]
        print(f"{number}/{len(downloads)} {kind} {label} {status}")
        log.append({"file": path.name if not status.startswith("failed") else "", "kind": kind, "label": label,
                    "timestamp": c["timestamp"], "original": c["original"], "status": status})

    with (DATA / "downloads.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=log[0].keys())
        writer.writeheader()
        writer.writerows(log)
    print(f"\nSaved the download log to data/downloads.csv. Next: python parse_charts.py")


if __name__ == "__main__":
    main()
