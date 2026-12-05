# Audit: The TikTok Billboard Top 50

This folder audits the existing dataset my custom dataset depends on: the **TikTok Billboard Top 50**, a weekly U.S. chart that Billboard and TikTok published from September 2023 to March 2025. My 35 core songs are every No. 1 on this chart, so how the chart was made, and what survives of it, shapes my whole dataset.

## Questions

1. How much of the chart still exists, now that Billboard has discontinued it?
2. Is the secondary source I used to choose my songs (Wikipedia's list of No. 1s) accurate?
3. Are the chart peaks recorded in my dataset, including the values Claude corrected, accurate?
4. What does the chart measure, and what does it leave out compared with my record of what actually circulated on TikTok? (Case study: "Maps," in `maps_case_study.md`)

## Provenance of the existing data

- **Publisher:** Billboard, in partnership with TikTok. The chart was announced on Sept. 14, 2023, as a weekly ranking of the most popular songs on TikTok in the U.S., "based on a combination of creations, video views, and user engagement by the U.S. TikTok community" ([TikTok Newsroom](https://newsroom.tiktok.com/tiktok-billboard-top-50-chart?lang=en)).
- **Status:** Discontinued after the chart dated March 1, 2025. Billboard no longer publishes it, so the weekly pages survive mainly as Wayback Machine captures.
- **What a chart page shows:** rank, title, artist, last week, peak and weeks on chart. It does not show creation or view counts, how the three inputs are weighted, or which version of a song produced the activity.
- **Where TikTok activity counts:** Billboard states that "activity on TikTok is not included in Billboard charts except for the TikTok Billboard Top 50" ([Billboard](https://www.billboard.com/music/chart-beat/yeah-yeah-yeahs-maps-number-1-tiktok-billboard-top-500-8-weeks-1235851369)).

## Method

| Step | Script | What it does |
|---|---|---|
| 1. Collect | `collect_wayback.py` | Asks the Wayback Machine's CDX API for every 200 HTML capture under `billboard.com/charts/tiktok-billboard-top-50/` (408 captures, at most one per day), then downloads one capture per dated chart URL and one undated capture per calendar week (138 pages). If a capture fails, it tries up to two other captures of the same week. |
| 2. Parse | `parse_charts.py` | Reads each page's printed "Week of …" date (not the date in the URL, which can differ) and its 50 rows. Builds every chart week from Sept. 16, 2023 to March 1, 2025, and matches my 50 selected songs by normalized title and artist. |
| 3. Compare | `compare_sources.py` | Compares the archived No. 1s with Wikipedia's list, and the archived peaks with the `chart_peak` values in my dataset. |

**Polite collection:** an honest User-Agent with my email, a 5-second pause after every request, only 200 responses saved, a 60-second wait and at most two retries when the server answered 429 or 503, and a cache so no page is fetched twice. The first full run met connection errors on about half the pages; I reran it three times and added the fallback to other captures before the archive count was trustworthy.

**Not published here:** the downloaded pages (`raw/`, 187 MB) are Billboard's content and are excluded by `.gitignore`. Every row in `data/chart_entries.csv` records the Wayback URL it came from, so anyone can open the source page or rebuild `raw/` with `collect_wayback.py`.

## Findings

**1. 75 of 77 weeks survive (97%).** The charts dated **2024-10-19** and **2024-10-26** have no capture in the Wayback Machine. The surviving weeks give 3,750 chart entries (`data/chart_entries.csv`, `data/chart_weeks.csv`).

**2. Wikipedia's No. 1 list holds up, with one gap the archive cannot close.** All 35 No. 1 songs on Wikipedia appear at No. 1 in the archive, and no archived No. 1 is missing from the list. 34 songs match on weeks at No. 1. "Maps" has 8 weeks on Wikipedia but 6 in the archive, because both missing weeks were "Maps" weeks; Billboard's own articles confirm those two weeks (see `maps_case_study.md`). One date differs in kind: Wikipedia gives SkeeYee's first week as 2023-09-14, which is the date in Billboard's URL; the page itself is the chart dated 2023-09-16. (`data/no1_comparison.csv`)

**3. 11 of 46 recorded peaks in my dataset were wrong, all in the comparison set.** One excluded song is listed too: it had no peak recorded. (`data/peak_comparison.csv`)

| Song | My original | Claude's correction | Archive |
|---|---|---|---|
| Beautiful Things | 1 | unknown | 2 |
| BIRDS OF A FEATHER | 1 | unknown | 3 |
| Hell N Back | 1 | unknown | 2 |
| Please Please Please | 1 | unknown | 2 |
| Espresso | 1 | unknown | 17 |
| Collide | 1 | unknown | not on chart |
| Her Way | 1 | unknown | not on chart |
| Gata Only | none | none | 5 (25 weeks) |
| La Diabla | none | none | 7 |
| Pedro | 2 | 2 | 5 |
| Taste | 9 | 9 | 3 |
| Pink Lemonade (excluded song) | blank | blank | 3 |

Claude was right to remove the seven impossible `1` values (these songs were chosen because they never reached No. 1), but it left four other wrong values untouched. Only the archive caught them. The archived peaks are now in `chart_peak_archive` in `../data/tiktok_fragments_v2.csv`, next to the original and corrected values.

**4. The year-end lists and the weekly chart measure different periods.** "Collide" and "Her Way" were TikTok's No. 1 and No. 3 U.S. songs of 2023, and "Pretty Little Baby" was TikTok's top song of 2025, yet none of them ever appears on the chart: the first two peaked before the chart launched, and the third rose after it ended.

**5. The chart folds versions back into the original.** "Maps" spread on TikTok as a sped-up remix of one chorus line, but it charted as "Maps," credited to Yeah Yeah Yeahs, the 2003 recording. A cover recording, "Like A Prayer (Choir Version)," charted separately. Billboard also printed one title censored ("Mr. Take Ya B*tch"). (`maps_case_study.md`)

## Limits

- **Two weeks are unrecoverable from the archive.** Results for October 2024 rely on Billboard's articles instead.
- **Captures are not always clean.** Five pages had no chart rows, probably because they were captured before the chart content loaded; the URL date and the printed chart date sometimes disagree. I used the printed date.
- **Title matching is rule-based.** Titles are lowercased and stripped of punctuation and parentheses; one censored title needed a written alias (`TITLE_ALIASES` in `parse_charts.py`). A song charting under a very different title would be missed.
- **The chart's inputs cannot be audited.** Billboard published names for its inputs but not their values or weights, so I can audit what the chart said, not how it calculated it.
- **The rule for versions is inferred.** I found no published rule for how this chart combined remixes; the reading above comes from two examples and Billboard's description of "Maps."

## Files

| File | Contents |
|---|---|
| `data/wayback_captures.csv` | Every capture the CDX API returned |
| `data/downloads.csv` | Each page downloaded, with its capture and status |
| `data/chart_entries.csv` | 3,750 rows: chart week, rank, title, artist, source page, Wayback URL |
| `data/chart_weeks.csv` | All 77 expected weeks and whether a chart survives |
| `data/my_songs_on_chart.csv` | My 50 songs: weeks on chart, best rank, first and last week |
| `data/no1_comparison.csv` | Wikipedia's weeks at No. 1 against the archive |
| `data/peak_comparison.csv` | My original, corrected and archived peak for each song |
| `maps_case_study.md` | How one song's TikTok activity became one chart entry |

## Reproduce

```
pip install requests beautifulsoup4
python collect_wayback.py      # needs the internet; about 15 minutes; rerun if it stops
python parse_charts.py
python compare_sources.py
cd .. && python code/build_v2_dataset.py   # adds the archived peaks to the main dataset
```
