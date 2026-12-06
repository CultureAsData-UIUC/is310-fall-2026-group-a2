"""
compare_sources.py  (step 3 of the audit: works offline)

Compares the archived TikTok Billboard Top 50 (data/chart_entries.csv) with
the two sources my dataset relied on:

  1. Wikipedia's list of No. 1 songs, which chose my 35 core songs
     -> data/no1_comparison.csv: every week, Wikipedia's No. 1 next to the archived No. 1
  2. The chart_peak values in my dataset (my original entries and Claude's corrections)
     -> data/peak_comparison.csv: each song's original, corrected and archived peak

Run from this folder:  python compare_sources.py
"""

import csv
from datetime import date, timedelta
from pathlib import Path

HERE = Path(__file__).parent
DATA = HERE / "data"
PARENT = HERE.parent / "data"

entries = list(csv.DictReader((DATA / "chart_entries.csv").open(encoding="utf-8")))
weeks = list(csv.DictReader((DATA / "chart_weeks.csv").open(encoding="utf-8")))
songs_on_chart = {r["item_id"]: r for r in csv.DictReader((DATA / "my_songs_on_chart.csv").open(encoding="utf-8"))}
fragments = {r["item_id"]: r for r in csv.DictReader((PARENT / "tiktok_fragments_v2.csv").open(encoding="utf-8"))}
songs = list(csv.DictReader((PARENT / "song_list.csv").open(encoding="utf-8")))

# 1. Wikipedia's No. 1 songs against the archive, song by song
#    (Wikipedia's runs at No. 1 are not always consecutive, so weeks are compared as counts)
rows = []
for s in songs:
    r = songs_on_chart[s["item_id"]]
    if not r["wikipedia_weeks_at_no1"]:
        continue
    wiki, found = int(r["wikipedia_weeks_at_no1"]), int(r["weeks_at_no1_found"] or 0)
    rows.append({"item_id": s["item_id"], "song_title": s["song_title"],
                 "wikipedia_first_week_at_no1": r["wikipedia_first_week_at_no1"],
                 "wikipedia_weeks_at_no1": wiki, "archived_weeks_at_no1": found,
                 "result": "match" if wiki == found else f"archive shows {wiki - found} fewer week(s)"})
with (DATA / "no1_comparison.csv").open("w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=rows[0].keys())
    writer.writeheader()
    writer.writerows(rows)
archived_no1 = {e["title"] for e in entries if e["rank"] == "1"}
missing_weeks = [w["chart_week"] for w in weeks if w["archived"] == "no"]

# 2. Peaks: my original value, Claude's correction, and what the archive shows
peak_rows = []
for s in songs:
    k = s["item_id"]
    frag = fragments.get(k, {})
    found = songs_on_chart.get(k, {})
    archived_peak = found.get("best_rank") or "not found"
    original = frag.get("chart_peak_original", s["chart_peak"])
    corrected = frag.get("chart_peak_corrected", "")
    peak_rows.append({
        "item_id": k, "song_title": s["song_title"],
        "in_dataset": "yes" if frag else "no (excluded)",
        "chart_peak_original": original, "chart_peak_corrected": corrected,
        "archived_peak": archived_peak, "archived_weeks": found.get("weeks_found", ""),
        "original_matches_archive": "yes" if original == archived_peak or (original == "none" and archived_peak == "not found") else "no",
    })
with (DATA / "peak_comparison.csv").open("w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=peak_rows[0].keys())
    writer.writeheader()
    writer.writerows(peak_rows)

from collections import Counter
print(f"Wikipedia No. 1 songs: {len(rows)}; distinct No. 1 songs in the archive: {len(archived_no1)}")
print("Weeks at No. 1:", dict(Counter(r["result"] for r in rows)), "| weeks with no archived chart:", missing_weeks)
for r in rows:
    if r["result"] != "match":
        print(f"  {r['song_title']}: Wikipedia {r['wikipedia_weeks_at_no1']} weeks, archive {r['archived_weeks_at_no1']}")
print("\nPeaks: original value matches the archive:", dict(Counter(r["original_matches_archive"] for r in peak_rows)))
for r in peak_rows:
    if r["original_matches_archive"] == "no":
        print(f"  {r['item_id']:>2} {r['song_title'][:28]:<28} original {r['chart_peak_original']:<5} corrected {r['chart_peak_corrected']:<8} archive {r['archived_peak']}")
