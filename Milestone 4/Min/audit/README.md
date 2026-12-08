# Audit of the existing chart archive

**Source:** Güncel Gürsel Artıktay, *National Music Charts on YouTube and Spotify, 43 Countries, May 2018 to October 2026*, version 1.0.1, https://doi.org/10.5281/zenodo.23645386. Retrieved December 7, 2026.

The source supports a study of chart divergence and reconvergence. Its data is a researcher-produced archive of Spotify/YouTube listings, with artist-country assignments derived from Wikidata, overrides, and chart-based fallback. It is not an independent survey of listeners. The full release contains multiple years and platforms; this project selectively inspects the 2026 Spotify positions, selected source code, and the 500-case YouTube validation table. The source author describes AI assistance and author review. Those are attributed workflow declarations, not procedures repeated here.

## Preserved inputs and boundaries

`source/README.md` is the upstream README, not this project's documentation. `spotify_top200_positions_2026.csv.gz` is the original compressed 96,000-position file. Initial downloads were checked against Zenodo's MD5 checksums. `source_manifest.json` records SHA-256 hashes of the preserved inputs, including extracted files. Selected files from `code.zip` and `validation_sample.zip` were extracted without executing code; proprietary workbooks are not used as project datasets.

| Input | Audit purpose |
| --- | --- |
| `source/spotify_top200_positions_2026.csv.gz` | Actual dates, ranks, stream counts, track IDs |
| `source/sp_analyze.py` | Lead-artist selection, country fallback and overrides in Spotify workflow |
| `source/make_validation_sample.py` | Source's validation sampling procedure |
| `source/validate_eval.py` | PR–US equivalence and unknown-case exclusion |
| `source/wd_parse.py` | Context for artist identity/country retrieval |
| `source/dogrulama_sonuclari.csv` | Supplied 500-case YouTube validation results |
| `source/coding_instruction.txt` | Meaning of coded country and diaspora fields |
| `source/validation_results.json` | Reported validation summary |
| `source/validation_author_check.json` | Author's declaration of checking all 500 codes |
| `source/home_overrides.csv` | Manual country overrides; reasons preserved |
| `source/kworb_us_live.html`, `source/spotify_us_dated.html` | What the two source-access checks returned |

The author's scripts include absolute `/home/claude/...` paths. They are evidence for inspection; the project does not claim they can run unchanged here or that the entire original study was reproduced.

## Method and results

Run `python code/analyze_project.py` from the parent project folder. It checks unique keys and fixed sample sizes, writes the custom verification table, extracts three shared chart dates, matches Spotify track IDs, and reproduces country-code validation under two rules. It does not query the internet.

1. **Temporal coverage:** `coverage.csv` shows 11 dates per selected national market and 42 for Global. National dates are 28 days apart. October 15 is absent nationally. Therefore, 40 original positions cannot be cross-checked on their own date; the ten Global positions can. All ten counts agree, with three featured-credit formatting disagreements.
2. **Threshold sensitivity:** `spotify_top10_three_dates.csv` preserves 150 source rows from August 13, September 10, and October 8. `overlap_by_date.csv` compares national Top 10 IDs against Global Top 10 and Global Top 200. A zero in Top 10 does not necessarily mean absence from Top 200. National chart ranks and totals are not equal-sized audiences, and Global is not independent of national listening.
3. **Country-rule sensitivity:** `country_rule_sensitivity.csv` holds all 500 supplied validation cases. Ten unknowns are excluded from agreement denominators. Strict country-code matching yields 424/490 (86.5%); the supplied evaluator's PR–US equivalence yields 435/490 (88.8%). The script asserts that every reproduced source-rule result equals the original `eslesme` value. Eleven cases change; it does not reclassify the artists. These validation data concern YouTube, not Spotify.

`results.json` contains computed counts alongside the source's own validation summary and review declaration, explicitly nested as source material. It should not be read as an independently repeated human validation exercise.

## What a country code hides

The upstream Spotify analysis takes the first credited artist as lead, uses Wikidata when matched, applies manual overrides, and otherwise infers a home country from where an artist's chart-stream share is greatest. A lead-only rule loses collaborator relationships; a chart-based fallback also makes “home” partly dependent on the consumption data being analyzed. The overrides map fictional KPop Demon Hunters acts to the U.S. based on film production. That rule does not by itself resolve the identities of performers, languages, or audiences. The project preserves those reasons rather than deciding their one true nationality.

The coding instructions instead discuss where a career is based, with diaspora and uncertain cases separately recorded. This is not identical to citizenship. The PR–US equivalence is an operational choice inside validation, not evidence that the two categories are culturally interchangeable. Reporting both calculations makes the choice inspectable.

## Source-access failure and limits

`source_access_checks.csv` records two requests. The live U.S. Kworb page displayed December 3, 2026; the dated Spotify URL returned HTTP 200 but only an application shell without requested chart rows in the downloaded HTML. Access to a page was not treated as numeric verification. No login, export, browser interaction, or bypass was attempted; historical direct Spotify figures remain unverified.

The three audit dates are sampled, not consecutive. No short-lived entries between those dates are observed. The custom and archive data share platform provenance, so agreement does not demonstrate an independent measurement of listening. The chart comparison uses top-position sets, not stream-weighted shares or population-adjusted reach. No new human artist-country labels were collected. The source's reported agreement is reproduced under its stated code rule, but its external cited evidence has not been independently reviewed case by case. Preserve this distinction when reusing the tables.
