"""
build_v2_dataset.py

Separates my original values from the values Claude corrected, and records
which list each song came from, as my instructor asked after Milestone 2.

Reads:
    data/tiktok_fragments.csv           current dataset (after Claude's corrections)
    the same file at commit BEFORE_AI   my values before Claude's corrections (from git history)
    songs_to_collect.md                 my selection list (first week at No. 1, weeks at No. 1)
    data/verified_release_dates.csv     release dates I looked up myself to check the corrections

Writes (nothing is overwritten):
    data/tiktok_fragments_v2.csv        one row per song, original and corrected values side by side
    data/ai_corrections_log.csv         every cell Claude changed, one row per change
    data/song_lists.csv                 every list a song came from, one row per song and list

Run from this folder:  python3 build_v2_dataset.py
"""

import csv
import re
import subprocess
from pathlib import Path

HERE = Path(__file__).parent
CURRENT = HERE / "data" / "tiktok_fragments.csv"
REPO_PATH = "Milestone 2/Darren/data/tiktok_fragments.csv"
BEFORE_AI = "62c27e1"   # "Complete 50 songs" (2026-11-02), last commit before Claude's corrections
AFTER_AI = "0d11057"    # "Add Apple Music as genre source" (2026-11-02), the commit with Claude's corrections

SOURCES = {
    "wikipedia": "https://en.wikipedia.org/wiki/TikTok_Billboard_Top_50",
    "rotd_2024": "https://www.recordoftheday.com/news-and-press/year-on-tiktok-music-report-2024",
    "tiktok_us_2024": "https://newsroom.tiktok.com/en-us/year-on-tiktok-2024",
    "blavity_2023": "https://blavity.com/tiktoks-top-songs-of-2023-led-by-justine-skye-toosii-doechii",
    "tiktok_2025": "https://newsroom.tiktok.com/tiktok-reveals-the-top-artists-and-songs-of-2025?lang=en",
}

# Comparison set (songs 36-50): typed from the "TikTok list it comes from" column of songs_to_collect.md.
# (list_name, list_year, geography, list_rank, source_key, note)
COMPARISON_LISTS = {
    36: [("Year on TikTok Top Tracks", 2024, "UK", 1, "rotd_2024", ""),
         ("Year on TikTok Top Tracks", 2024, "Global", 7, "rotd_2024", "")],
    37: [("Year on TikTok Top Tracks", 2024, "UK", 3, "rotd_2024", ""),
         ("Year on TikTok Top Tracks", 2024, "Global", 10, "rotd_2024", "")],
    38: [("Year on TikTok Top Tracks", 2024, "UK", 7, "rotd_2024", ""),
         ("Year on TikTok Top Tracks", 2024, "Global", 8, "rotd_2024", "")],
    39: [("Year on TikTok Top Tracks", 2024, "UK", 8, "rotd_2024", "")],
    40: [("Year on TikTok Top Tracks", 2024, "UK", 9, "rotd_2024", "")],
    41: [("Year on TikTok Top Tracks", 2024, "UK", 10, "rotd_2024", "")],
    42: [("Year on TikTok Top Tracks", 2024, "Global", 1, "rotd_2024", "")],
    43: [("Year on TikTok Top Tracks", 2024, "Global", 2, "rotd_2024", "")],
    44: [("Year on TikTok Top Tracks", 2024, "Global", 6, "rotd_2024", "")],
    45: [("Year on TikTok", 2024, "US", "", "tiktok_us_2024", "named among hits behind the top US artist; no rank given")],
    46: [("Year on TikTok", 2024, "US", "", "tiktok_us_2024", "named among hits behind the top US artist; no rank given")],
    47: [("Year on TikTok", 2024, "US", "", "tiktok_us_2024", "named among hits behind the top US artist; no rank given")],
    48: [("TikTok top songs", 2023, "US", 1, "blavity_2023", "secondary source; check against TikTok's own announcement")],
    49: [("TikTok top songs", 2023, "unknown", "", "blavity_2023", "named as revived through a sped-up version; no rank given")],
    50: [("TikTok top songs", 2025, "US", 1, "tiktok_2025", "after the TikTok Billboard Top 50 ended"),
         ("TikTok top songs", 2025, "Global", 1, "tiktok_2025", "after the TikTok Billboard Top 50 ended")],
}

# Chart peaks Claude changed; their real peaks will come from the archived weekly charts (audit).
PENDING_AUDIT_NOTE = "peak to be checked against archived TikTok Billboard Top 50 pages"

DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def read_csv_text(text):
    return {row["item_id"]: row for row in csv.DictReader(text.splitlines())}


def git_version(commit):
    root = subprocess.run(["git", "rev-parse", "--show-toplevel"], cwd=HERE,
                          capture_output=True, text=True, check=True).stdout.strip()
    return subprocess.run(["git", "show", f"{commit}:{REPO_PATH}"], cwd=root,
                          capture_output=True, text=True, check=True).stdout


def no1_list():
    """item_id -> (first week at No. 1, weeks at No. 1) from songs_to_collect.md."""
    result = {}
    for line in (HERE / "songs_to_collect.md").read_text(encoding="utf-8").splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) == 6 and cells[1].isdigit() and DATE.match(cells[4]):
            result[cells[1]] = (cells[4], cells[5])
    return result


def valid_date(value):
    if not DATE.match(value):
        return False
    month, day = int(value[5:7]), int(value[8:10])
    return 1 <= month <= 12 and 1 <= day <= 31


def main():
    before = read_csv_text(git_version(BEFORE_AI))
    current = read_csv_text(CURRENT.read_text(encoding="utf-8"))
    no1 = no1_list()
    verified = {r["item_id"]: r for r in csv.DictReader(
        (HERE / "data" / "verified_release_dates.csv").open(encoding="utf-8"))}

    # 1. Log every cell that changed between my version and the corrected version
    log = []
    for item_id, row in current.items():
        old = before[item_id]
        for field, new_value in row.items():
            if old.get(field) == new_value:
                continue
            if field == "evidence_file":
                kind = "format: folder added to path"
            elif field == "platform_genre":
                kind = "format: source platform added to label"
            elif field == "release_year" and old[field][:4] == new_value:
                kind = "format: date shortened to year"
            else:
                kind = "value changed"
            entry = {"item_id": item_id, "song_title": row["song_title"], "field": field,
                     "original_value": old.get(field, ""), "corrected_value": new_value,
                     "change_type": kind, "verified": "", "verified_source": "", "note": ""}
            if field == "release_year" and item_id in verified:
                v = verified[item_id]
                entry["verified"] = "yes" if v["release_date_verified"][:4] == new_value else "disagree"
                entry["verified_source"] = v["verified_source"]
                entry["note"] = f"checked release date: {v['release_date_verified']}"
            elif field == "chart_peak":
                entry["verified"] = "pending_audit"
                entry["note"] = PENDING_AUDIT_NOTE
            log.append(entry)

    # 2. One row per song, original and corrected values side by side
    out_rows = []
    for item_id, row in current.items():
        old = before[item_id]
        first_week, weeks = no1.get(item_id, ("", ""))
        original_date = old["release_year"]

        issues = []
        if first_week and original_date == first_week:
            issues.append("original value is the first week at No. 1, not a release date")
        if not valid_date(original_date):
            issues.append("original value is not a valid date")
        if original_date[:4] != row["release_year"]:
            issues.append("corrected year differs from original year")

        out = {
            "item_id": item_id,
            "selection_group": "billboard_no1" if int(item_id) <= 35 else "tiktok_year_end",
            "song_title": row["song_title"],
            "artist": row["artist"],
            "release_date_original": original_date,
            "release_year_corrected": row["release_year"],
            "release_year_issue": "; ".join(issues),
            "release_date_verified": verified.get(item_id, {}).get("release_date_verified", ""),
            "chart_peak_original": old["chart_peak"],
            "chart_peak_corrected": row["chart_peak"],
            "first_week_at_no1": first_week,
            "weeks_at_no1": weeks,
        }
        for field, value in row.items():
            if field not in ("item_id", "song_title", "artist", "release_year", "chart_peak"):
                out[field] = value
        checks, notes = [], []
        if item_id in verified:
            v = verified[item_id]
            agrees = v["release_date_verified"][:4] == row["release_year"]
            checks.append("release_year: " + ("yes" if agrees else "disagree"))
            notes.append(v["note"])
        if old["chart_peak"] != row["chart_peak"]:
            checks.append("chart_peak: pending_audit")
            notes.append(PENDING_AUDIT_NOTE)
        out["correction_verified"] = "; ".join(checks)
        out["correction_note"] = "; ".join(notes)
        out_rows.append(out)

    # 3. One row per song and list
    list_rows = []
    for item_id, (first_week, weeks) in sorted(no1.items(), key=lambda x: int(x[0])):
        list_rows.append({"item_id": item_id, "list_name": "TikTok Billboard Top 50", "list_year": first_week[:4],
                          "geography": "US", "list_rank": 1, "list_date": first_week,
                          "source": SOURCES["wikipedia"], "note": f"{weeks} week(s) at No. 1"})
    for item_id, entries in COMPARISON_LISTS.items():
        for name, year, geo, rank, key, note in entries:
            list_rows.append({"item_id": item_id, "list_name": name, "list_year": year, "geography": geo,
                              "list_rank": rank, "list_date": "", "source": SOURCES[key], "note": note})

    for path, rows in [("tiktok_fragments_v2.csv", out_rows), ("ai_corrections_log.csv", log),
                       ("song_lists.csv", list_rows)]:
        with (HERE / "data" / path).open("w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
            writer.writeheader()
            writer.writerows(rows)
        print(f"Saved {len(rows)} rows to data/{path}")

    print("\nChanges by type:")
    counts = {}
    for entry in log:
        key = (entry["field"], entry["change_type"])
        counts[key] = counts.get(key, 0) + 1
    for (field, kind), n in sorted(counts.items()):
        print(f"  {field:<16}{kind:<45}{n:>3}")

    print("\nRows with a release-date issue:")
    for r in out_rows:
        if r["release_year_issue"]:
            print(f"  {r['item_id']:>2} {r['song_title'][:28]:<28} {r['release_date_original']:<11} -> "
                  f"{r['release_year_corrected']}  ({r['release_year_issue']})")


if __name__ == "__main__":
    main()
