"""
parse_charts.py  (step 2 of the audit: works offline on the pages in raw/)

Reads the archived chart pages that collect_wayback.py saved, and writes:
    data/chart_entries.csv     every chart entry found: chart week, rank, title, artist, source page
    data/chart_weeks.csv       every week the chart should have existed, and whether a copy survives
    data/my_songs_on_chart.csv each of my 50 selected songs: weeks found, best rank, first and last week

Run from this folder:  python parse_charts.py
"""

import csv
import re
from datetime import date, datetime, timedelta
from pathlib import Path

from bs4 import BeautifulSoup

HERE = Path(__file__).parent
RAW = HERE / "raw"
DATA = HERE / "data"
SONG_LIST = HERE.parent / "data" / "song_list.csv"
LIST_ORIGINS = HERE.parent / "data" / "list_origins.csv"

# Billboard dates its charts on Saturdays. The first and last chart dates come from
# Wikipedia's list of No. 1 songs (first week 2023-09-14 is a launch date, so the
# first Saturday chart is checked against the archive rather than assumed).
FIRST_CHART = date(2023, 9, 16)
LAST_CHART = date(2025, 3, 1)


def chart_date_from_page(soup):
    """The 'Week of September 23, 2023' line Billboard prints on chart pages."""
    text = soup.get_text(" ", strip=True)
    match = re.search(r"Week of ([A-Z][a-z]+ \d{1,2}, \d{4})", text)
    if match:
        return datetime.strptime(match.group(1), "%B %d, %Y").date()
    return None


def entries_from_page(soup):
    """(rank, title, artist) for each row of the chart."""
    entries = []
    for row in soup.select("div.o-chart-results-list-row-container"):
        title_tag = row.select_one("h3#title-of-a-story")
        if title_tag is None:
            continue
        rank_tag = row.select_one("span.c-label")
        artist_tag = title_tag.find_next("span", class_="c-label")
        rank_text = rank_tag.get_text(strip=True) if rank_tag else ""
        entries.append({
            "rank": int(rank_text) if rank_text.isdigit() else "",
            "title": title_tag.get_text(" ", strip=True),
            "artist": artist_tag.get_text(" ", strip=True) if artist_tag else "",
        })
    return entries


# Billboard censors some titles on the chart page. Each alias is written out here so the match is visible.
TITLE_ALIASES = {"mr. take ya b*tch": "mr. take ya bitch"}


def normalize(text):
    """Lowercase, drop parentheses and punctuation, so titles can be matched."""
    text = TITLE_ALIASES.get(text.strip().lower(), text)
    text = re.sub(r"\(.*?\)|\[.*?\]", "", text.lower())
    text = text.replace("&", "and")
    return re.sub(r"[^a-z0-9]+", " ", text).strip()


def main():
    downloads = list(csv.DictReader((DATA / "downloads.csv").open(encoding="utf-8")))

    # 1. Parse every saved page
    weeks = {}          # chart week -> (file, entries, capture url)
    page_log = []
    for d in downloads:
        if not d["file"]:
            continue
        soup = BeautifulSoup((RAW / d["file"]).read_text(encoding="utf-8"), "html.parser")
        week = chart_date_from_page(soup)
        if week is None and d["kind"] == "dated":
            week = date.fromisoformat(d["label"])
        entries = entries_from_page(soup)
        page_log.append({"file": d["file"], "chart_week": week or "", "entries": len(entries)})
        if week and entries and week not in weeks:
            weeks[week] = (d["file"], entries, f"https://web.archive.org/web/{d['timestamp']}/{d['original']}")

    # 2. Every entry, one row per week and rank
    with (DATA / "chart_entries.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["chart_week", "rank", "title", "artist", "source_file", "archive_url"])
        for week in sorted(weeks):
            file, entries, url = weeks[week]
            for e in entries:
                writer.writerow([week, e["rank"], e["title"], e["artist"], file, url])

    # 3. Which weeks survive
    expected, day = [], FIRST_CHART
    while day <= LAST_CHART:
        expected.append(day)
        day += timedelta(days=7)
    with (DATA / "chart_weeks.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["chart_week", "archived", "entries_parsed", "source_file"])
        for week in expected:
            file, entries, _ = weeks.get(week, ("", [], ""))
            writer.writerow([week, "yes" if entries else "no", len(entries), file])
    outside = sorted(w for w in weeks if w not in expected)

    # 4. My songs on the chart
    songs = list(csv.DictReader(SONG_LIST.open(encoding="utf-8")))
    wiki = {r["item_id"]: {"first_week_at_no1": r["list_date"], "weeks_at_no1": r["note"].split(" ")[0]}
            for r in csv.DictReader(LIST_ORIGINS.open(encoding="utf-8")) if r["list_name"] == "TikTok Billboard Top 50"}
    with (DATA / "my_songs_on_chart.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["item_id", "song_title", "artist", "weeks_found", "best_rank", "weeks_at_no1_found",
                         "first_week_found", "last_week_found", "wikipedia_first_week_at_no1", "wikipedia_weeks_at_no1"])
        for s in songs:
            want = normalize(s["song_title"])
            artist_word = normalize(s["artist"]).split(" ")[0]
            hits = []
            for week in sorted(weeks):
                for e in weeks[week][1]:
                    if normalize(e["title"]) == want and artist_word in normalize(e["artist"]):
                        hits.append((week, e["rank"]))
            ranks = [r for _, r in hits if r != ""]
            w = wiki.get(s["item_id"], {})
            writer.writerow([s["item_id"], s["song_title"], s["artist"], len(hits),
                             min(ranks) if ranks else "", sum(1 for r in ranks if r == 1),
                             hits[0][0] if hits else "", hits[-1][0] if hits else "",
                             w.get("first_week_at_no1", ""), w.get("weeks_at_no1", "")])

    archived = sum(1 for w in expected if w in weeks)
    print(f"Pages parsed: {len(page_log)}; pages with no chart rows: {sum(1 for p in page_log if not p['entries'])}")
    print(f"Chart weeks expected {FIRST_CHART} to {LAST_CHART}: {len(expected)}")
    print(f"Weeks with a surviving archived chart: {archived} ({archived / len(expected):.0%})")
    failed = sum(1 for d in downloads if d["status"].startswith("failed"))
    if failed:
        print(f"WARNING: {failed} downloads failed, so some 'missing' weeks may only be missing from raw/. "
              "Run collect_wayback.py again before trusting these numbers.")
    if outside:
        print(f"Chart weeks found outside that range: {', '.join(str(w) for w in outside)}")
    print("Saved data/chart_entries.csv, data/chart_weeks.csv, data/my_songs_on_chart.csv")


if __name__ == "__main__":
    main()
