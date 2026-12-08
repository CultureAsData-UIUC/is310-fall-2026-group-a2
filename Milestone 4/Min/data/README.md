# Custom dataset and field definitions

## Provenance and two transformations

1. **Cultural material → working representation:** Spotify listening is represented through dated platform chart lists and a third-party mirror. The Milestone 2 sample was documented as a transcription from Kworb, with official Spotify URLs for later checking. The exact October mirror HTML was not preserved. The original CSV is retained unchanged, including its collection date and source fields; that date is inherited from the earlier submission, not a new collection claim.
2. **Representation → structured data:** the original ranks 1–10 in four country markets plus Global became 50 position records. This revision turns those records into a verification dataset: an exact `(market, date, rank)` join is attempted against the archive, title/credit comparison is recorded, and source coverage failures remain explicit. A missing same-week source is not replaced by another week. The 150-row archive comparison is an audit extract, **not** an independently transcribed custom expansion.

CSV is portable, UTF-8 plain text. The script reads by header name and writes derived CSV files with standard quoting. One row in both custom files is one sampled chart position. Repeated recordings across markets are intentional, not duplicates.

## Original `initial_chart_sample.csv`

Copied byte-for-byte from [Milestone 2](../../../Milestone%202/Min/initial_chart_sample.csv). Fields retained:

| Field | Meaning |
| --- | --- |
| `record_id` | Local market/rank key; unique only within this original sample |
| `chart_week_end` | Chart week ending, October 15, 2026 |
| `platform` | Spotify |
| `market_code`, `market_name` | Selected country market or Global |
| `market_scope` | Country market or Global aggregate |
| `macro_region` | Original broad geographic grouping; not used or retained in revised table |
| `rank` | Position within that chart |
| `track_title`, `credited_artist` | Credits as previously transcribed |
| `weekly_streams` | Original mirror-reported count, not independently verified against Spotify |
| `weeks_on_chart`, `peak_rank` | Original mirror-reported history fields; not validated by this revision |
| `source_url` | Immediate mirror URL; currently mutable |
| `official_chart_url` | Dated Spotify chart route, not a successful direct download |
| `collection_date` | Date recorded in the original submission |

## Final `chart_verification.csv`

Contains the original fields except `macro_region`, plus:

| Field | Meaning and allowed values |
| --- | --- |
| `verification_source` | Versioned Zenodo source DOI |
| `verification_date` | Date of this audit, 2026-12-07 |
| `verification_status` | `date_not_covered`; `agreement_after_credit_normalization`; `credit_disagreement` |
| `archive_track_id` | ID only when same-date market/rank and normalized title/credits agree; blank otherwise |
| `reported_streams_archive` | Stream count at the same-date market/rank, even when a credit disagreement prevents identity confirmation |
| `reported_streams_spotify_direct` | Blank for every row: direct verification not completed |
| `stream_delta_archive_minus_initial` | Numeric archive-minus-original difference, or blank when date not covered; zero is an actual count agreement |
| `match_method` | Same date/market/rank followed by normalized title/credit comparison, or `none` |
| `official_verification_status` | `not_completed` for every row |
| `review_note` | Why the status was assigned and which source layer was checked |

The code normalizes Unicode NFC, case, curly apostrophes, and whitespace, and joins the archive's ` | ` credits with commas. It does not delete featured artists, strip parentheses, infer nationality, merge alternate recordings, or use nearest-date matches. All three credit disagreements involve featured-credit formatting; they stay flagged instead of being silently promoted to verified matches. Seven rows receive archive IDs. All ten Global counts agree numerically; the 40 country rows have no same-date archive comparison. No match is a claim about original audio identity beyond the supplied source identifiers.

The dataset is useful for inspecting verification labor, not estimating listener populations. No country or language of a recording is inferred. Source restrictions and licensing are described in the [project README](../README.md).
