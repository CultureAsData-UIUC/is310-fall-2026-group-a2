# Min Kim — When Does a Hit Become Global?

**IS310 · Group A2 · Milestone 4 · December 7, 2026**

This project continues Min's Spotify country-market/Global chart comparison. It brings together a 50-position custom verification dataset, a 150-position extract from a versioned archive, and a reproducible audit of dates, credit formatting, and country-assignment rules.

## Start here

| Read or reuse | File |
| --- | --- |
| Individual data essay, adapted from the course template | [data-essay.md](data-essay.md) |
| Final custom dataset and data dictionary | [chart_verification.csv](data/chart_verification.csv), [field definitions](data/README.md) |
| Preserved Milestone 2 sample | [initial_chart_sample.csv](data/initial_chart_sample.csv) |
| Existing-data audit, findings, and limits | [audit/README.md](audit/README.md) |
| Rebuild all tables without network access | [code/analyze_project.py](code/analyze_project.py) |
| Executed analysis and figures | [notebooks/analysis.ipynb](notebooks/analysis.ipynb) |
| Downloadable chart | [PNG](images/global_overlap.png), [interactive HTML](images/global_overlap.html) |
| Change and labor record | [PROCESS.md](PROCESS.md) |

## Question and scope

How do source layers, sampled dates, chart thresholds, and matching rules shape what can be said about the relationship between national hits and Spotify's Global chart? A row in the custom data remains a **chart position**, not a unique song, artist nationality, or listener. The same recording can appear in several markets. The four markets (U.S., Brazil, Nigeria, South Korea) are selected cases, not continental representatives.

The original 50 rows concern October 15, 2026. The final verification table preserves their reported fields and adds evidence/status columns. The archive's country charts do not cover that exact date: the 40 national rows are explicitly `date_not_covered`, not silently matched to another week. Ten Global records have matching archive stream counts, with three credit-format differences left flagged. Direct Spotify numeric verification remains **not completed**.

The separate archive comparison uses ranks 1–10 in all five charts on August 13, September 10, and October 8 (150 positions). These are three four-weekly snapshots, not three consecutive weeks. Matching is by Spotify track ID. The comparison includes Global Top 10 and Top 200 thresholds; widening the threshold can turn a zero into a match.

The country-rule audit uses the source's **YouTube** validation data. It must not be described as Spotify accuracy. Its strict-code agreement is 424/490; applying the supplied PR–US equivalence rule yields 435/490, matching the source report. See the eleven changed records in `audit/country_rule_sensitivity.csv`.

## Reproduce

The table-building script needs only Python's standard library (Python 3.10+):

```sh
python code/analyze_project.py
```

Run that command from this `Min` folder, or pass the script's full path from another directory. It reads preserved files and rewrites only the derived CSV/JSON outputs. It does not query live services or execute the archived author's code.

For the notebook and figures, use Python **3.11+**, create a local environment if needed, and install:

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

On Windows PowerShell, activate with `.\.venv\Scripts\Activate.ps1`. In VS Code/Jupyter select that environment and run `notebooks/analysis.ipynb` from top to bottom. The notebook supports a working directory of either `Min` or `Min/notebooks`. It rebuilds tables, displays the audit, and writes PNG/HTML figures. No network is required. GitHub may not show the interactive chart; the saved PNG remains visible in the essay and the HTML opens locally.

`requirements.txt` pins the packages used to execute the notebook. Do not commit `.venv`. Source pages and the full 2026 archive are preserved with SHA-256 hashes in `audit/source_manifest.json`. These hashes identify the inputs; they do not certify the truth of the source claims.

## What changed after Milestone 2

- Preserved the initial CSV unchanged instead of overwriting it.
- Added record-level verification status and source-layer distinctions.
- Removed `macro_region` from the revised dataset.
- Investigated temporal coverage instead of forcing a nearest-week join.
- Expanded the archive comparison across three common dates using stable track IDs.
- Tested how changing Global Top 10 to Top 200 changes the finding.
- Recomputed a country-validation result under two explicit rules.
- Kept failed direct-source access and unresolved credits visible.

This addresses the feedback through evidence and a narrower claim. It does not claim complete historical Spotify verification, consecutive-week coverage, or a new human-coded artist-identity dataset.

## Reuse, attribution, and AI

Data/documentation created here use CC BY 4.0; code uses MIT under the [repository license](../../LICENSE). The archive is Güncel Gürsel Artıktay's Zenodo v1.0.1, [DOI 10.5281/zenodo.23645386](https://doi.org/10.5281/zenodo.23645386), supplied under CC BY 4.0 for data/documentation and MIT for code. Retain that attribution when reusing the extract or audit. Saved Kworb/Spotify pages remain third-party material; our license does not grant rights to their content. No audio, lyrics, private listener information, or account credentials are collected.

**Cite this contribution:** Kim, Min. 2026. *When Does a Hit Become Global? Chart Thresholds, Missing Weeks, and the Classifications Behind Music Data*. IS310 Group A2, University of Illinois Urbana-Champaign.

**AI assistance:** Codex implemented and ran the audit, generated the notebook and charts, and drafted the essay/documentation. Decisions and limits are recorded in [PROCESS.md](PROCESS.md); the project does not claim independently performed student manual coding or source checks. The student remains responsible for reviewing and explaining the work before final course publication.
