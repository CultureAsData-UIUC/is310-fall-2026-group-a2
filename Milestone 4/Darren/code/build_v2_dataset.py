"""
build_v2_dataset.py

Separates my original values from the values Claude corrected, and records
which list each song came from, as my instructor asked after Milestone 2.

Reads:
    data/tiktok_fragments.csv           current dataset (after Claude's corrections)
    the same file at commit BEFORE_AI   my values before Claude's corrections (from git history)
    songs_to_collect.md                 my selection list (first week at No. 1, weeks at No. 1)
    data/verified_release_dates.csv     release dates I looked up myself to check the corrections
    data/category_review.csv            my revised tiktok_use for songs first coded `other`
    audit/data/peak_comparison.csv      each song's peak on the archived TikTok Billboard Top 50 (see audit/)

Writes (nothing is overwritten):
    data/tiktok_fragments_v2.csv        one row per song, original and corrected values side by side
    data/ai_corrections_log.csv         every cell Claude changed, one row per change
    data/list_origins.csv                 every list a song came from, one row per song and list

Run from this folder:  python3 build_v2_dataset.py
"""

import csv
import re
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent   # the Darren folder (this script lives in code/)
CURRENT = HERE / "data" / "tiktok_fragments.csv"
REPO_PATH = "Milestone 2/Darren/data/tiktok_fragments.csv"
BEFORE_AI = "62c27e1"   # "Complete 50 songs" (2026-11-02), last commit before Claude's corrections
AFTER_AI = "0d11057"    # "Add Apple Music as genre source" (2026-11-02), the commit with Claude's corrections

SOURCES = {
    "wikipedia": "https://en.wikipedia.org/wiki/TikTok_Billboard_Top_50",
    "rotd_2024": "https://www.recordoftheday.com/news-and-press/year-on-tiktok-music-report-2024",
    "musicweek_2024": "https://musicweek.com/digital/read/tiktok-s-2024-year-end-report-reveals-key-role-in-chart-results-and-artist-breakthroughs/090992",
    "tiktok_us_2024": "https://newsroom.tiktok.com/year-on-tiktok-2024",
    "dmn_us_2024": "https://www.digitalmusicnews.com/2024/12/04/tiktok-trends-top-tracks-of-2024/",
    "tiktok_2023": "https://newsroom.tiktok.com/year-on-tiktok-2023?lang=en",
    "tiktok_2025": "https://newsroom.tiktok.com/tiktok-reveals-the-top-artists-and-songs-of-2025?lang=en",
    "hypebeast_2025": "https://hypebeast.com/2025/12/tiktok-music-recap-2025-global-artist-of-the-year-katseye-enhypen-bad-bunny-stray-kids-taylor-swift-lady-gaga-doechii-anxiety",
}

# TikTok year-end lists, checked on 2026-12-03 against the sources above.
# The 2024 UK and Global orders (Record of the Day) match the Music Week report.
# The 2024 US ranks come from Digital Music News, because TikTok's own post gives no ranks.
# (list_name, list_year, geography, list_rank, source_key, note)
UK = ("Year on TikTok Top Tracks", 2024, "UK")
GL = ("Year on TikTok Top Tracks", 2024, "Global")
US = ("Year on TikTok Top Songs", 2024, "US")

# Comparison set (songs 36-50): the list each song was selected from, plus other lists it appears on.
COMPARISON_LISTS = {
    36: [UK + (1, "rotd_2024", ""), GL + (7, "rotd_2024", "")],
    37: [UK + (3, "rotd_2024", ""), GL + (10, "rotd_2024", "")],
    38: [UK + (7, "rotd_2024", ""), GL + (8, "rotd_2024", ""), US + (7, "dmn_us_2024", "added when checking sources")],
    39: [UK + (8, "rotd_2024", "")],
    40: [UK + (9, "rotd_2024", "")],
    41: [UK + (10, "rotd_2024", "")],
    42: [GL + (1, "rotd_2024", ""), US + (10, "dmn_us_2024", "added when checking sources")],
    43: [GL + (2, "rotd_2024", "")],
    44: [GL + (6, "rotd_2024", "")],
    45: [("Year on TikTok Top Artists", 2024, "US", "", "tiktok_us_2024", "named among the hits behind the No. 1 US artist; not in the US Top 10 Songs")],
    46: [("Year on TikTok Top Artists", 2024, "US", "", "tiktok_us_2024", "named among the hits behind the No. 1 US artist; not in the US Top 10 Songs")],
    47: [("Year on TikTok Top Artists", 2024, "US", "", "tiktok_us_2024", "named among the hits behind the No. 1 US artist; not in the US Top 10 Songs")],
    48: [("Year on TikTok Top Songs", 2023, "US", 1, "tiktok_2023", "listed as Collide (more sped up)"),
         ("Year on TikTok Top Songs", 2023, "Global", 3, "tiktok_2023", "listed as Collide (more sped up); added when checking sources")],
    49: [("Year on TikTok Top Songs", 2023, "US", 3, "tiktok_2023", "listed as Her Way (Sped Up)")],
    50: [("TikTok Top Songs", 2025, "Global", 1, "tiktok_2025", "after the TikTok Billboard Top 50 ended"),
         ("TikTok Top Songs", 2025, "US", 1, "hypebeast_2025", "after the TikTok Billboard Top 50 ended; secondary source")],
}

# No. 1 songs (1-35) that also appear on a 2024 year-end list. Found when checking the sources above.
# The 2023 US and Global lists contain none of the No. 1 songs; the 2025 lists were not checked for them.
NO1_YEAR_END = {
    9: [US + (5, "dmn_us_2024", ""), UK + (4, "musicweek_2024", "")],
    12: [UK + (6, "musicweek_2024", "")],
    13: [US + (2, "dmn_us_2024", "")],
    15: [US + (3, "dmn_us_2024", ""), GL + (5, "musicweek_2024", "")],
    16: [US + (1, "dmn_us_2024", "listed as Million Dollar Baby (VHS)"), UK + (5, "musicweek_2024", ""), GL + (4, "musicweek_2024", "")],
    17: [US + (6, "dmn_us_2024", ""), UK + (2, "musicweek_2024", "")],
    19: [GL + (3, "musicweek_2024", "")],
    24: [GL + (9, "musicweek_2024", "")],
}

# Chart peaks are checked against the archived weekly charts collected in audit/.
ARCHIVE_NOTE = "checked against 75 of 77 archived weekly TikTok Billboard Top 50 charts"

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
    for line in (HERE / "milestone2" / "songs_to_collect.md").read_text(encoding="utf-8").splitlines():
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
    recoded = {r["item_id"]: r["my_tiktok_use_v2"] for r in csv.DictReader(
        (HERE / "data" / "category_review.csv").open(encoding="utf-8")) if r["my_tiktok_use_v2"]}
    archive_path = HERE / "audit" / "data" / "peak_comparison.csv"
    archive = {r["item_id"]: r for r in csv.DictReader(archive_path.open(encoding="utf-8"))} if archive_path.exists() else {}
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
                peak = archive.get(item_id, {}).get("archived_peak", "")
                entry["verified"] = ("correction right: original value was wrong" if peak and peak != old.get(field)
                                     else "pending_audit")
                entry["verified_source"] = "audit/data/peak_comparison.csv" if peak else ""
                entry["note"] = f"archived peak: {peak}; {ARCHIVE_NOTE}" if peak else ""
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
            "chart_peak_archive": archive.get(item_id, {}).get("archived_peak", ""),
            "chart_weeks_archive": archive.get(item_id, {}).get("archived_weeks", ""),
            "first_week_at_no1": first_week,
            "weeks_at_no1": weeks,
        }
        for field, value in row.items():
            if field not in ("item_id", "song_title", "artist", "release_year", "chart_peak"):
                out[field] = value
            if field == "tiktok_use":
                # v1 = my first coding; v2 = after reviewing every `other`
                out["tiktok_use_v2"] = recoded.get(item_id, value)
        checks, notes = [], []
        if item_id in verified:
            v = verified[item_id]
            agrees = v["release_date_verified"][:4] == row["release_year"]
            checks.append("release_year: " + ("yes" if agrees else "disagree"))
            notes.append(v["note"])
        if old["chart_peak"] != row["chart_peak"]:
            peak = archive.get(item_id, {}).get("archived_peak", "")
            checks.append("chart_peak: original wrong, archived peak " + peak if peak else "chart_peak: pending_audit")
            notes.append(ARCHIVE_NOTE)
        out["correction_verified"] = "; ".join(checks)
        out["correction_note"] = "; ".join(notes)
        out_rows.append(out)

    # 3. One row per song and list
    list_rows = []
    for item_id, (first_week, weeks) in sorted(no1.items(), key=lambda x: int(x[0])):
        list_rows.append({"item_id": item_id, "list_name": "TikTok Billboard Top 50", "list_year": first_week[:4],
                          "geography": "US", "list_rank": 1, "list_date": first_week,
                          "source": SOURCES["wikipedia"], "note": f"{weeks} week(s) at No. 1"})
    for item_id, entries in list(NO1_YEAR_END.items()) + list(COMPARISON_LISTS.items()):
        for name, year, geo, rank, key, note in entries:
            list_rows.append({"item_id": item_id, "list_name": name, "list_year": year, "geography": geo,
                              "list_rank": rank, "list_date": "", "source": SOURCES[key], "note": note})

    for path, rows in [("tiktok_fragments_v2.csv", out_rows), ("ai_corrections_log.csv", log),
                       ("list_origins.csv", list_rows)]:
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
