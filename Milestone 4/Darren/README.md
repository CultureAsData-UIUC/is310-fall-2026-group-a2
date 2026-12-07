# TikTok Song Fragments: Dataset and Audit

*Darren (Hongju) Jin · IS 310: Culture as Data, Fall 2026 · Group A2*

This folder holds a hand-made dataset of the fragments of 46 songs that circulated on TikTok, a smaller dataset of 35 individual TikTok videos, and an audit of the TikTok Billboard Top 50, the chart those songs were chosen from.

**Start here**

| If you want to… | Open |
|---|---|
| Use the main dataset | `data/tiktok_fragments_v2.csv` (fields below) |
| See what one song-level code hides | `data/video_observations.csv` |
| See the figures and summary tables | `notebooks/analysis.ipynb` |
| Read the audit | `audit/README.md` and `audit/maps_case_study.md` |
| Read the argument | `data-essay.qmd` |
| See how this changed since Milestone 2 | `milestone2/` |

## Folder layout

```
README.md            this file
data-essay.qmd       final data essay
ai-chat-log.md       AI use statement
requirements.txt     Python packages for every script and the notebook
data/                the datasets and their supporting tables
audit/               the TikTok Billboard Top 50 audit (scripts, data, write-up)
code/                data entry tool, v2 builder, Milestone 2 summary script
notebooks/           analysis notebook that makes the essay's figures
images/              figures used in the essay
evidence/            screenshots of the 46 TikTok sound pages
milestone2/          Milestone 2 documentation and instructor feedback, kept as a record
```

**To run:** from this folder, `pip install -r requirements.txt`. Run scripts from here, for example `python code/build_v2_dataset.py`. Open the notebook from `notebooks/`.

## Question

What happens to a song's artistic context and lyrical meaning when TikTok turns it into a short, reusable sound? The dataset records, song by song, which part of the song circulated, in what version, how creators used it, and whether that use keeps what the full song is about.

## Cultural sources

| Source | What it provided | How it was checked |
|---|---|---|
| TikTok Billboard Top 50 (Sept. 2023 to March 2025), via Wikipedia's list of No. 1 songs | The 35 core songs: every song that reached No. 1 | All 35 confirmed against 75 archived weekly chart pages (`audit/`) |
| TikTok's year-end lists (2023, 2024, 2025) | 15 comparison songs that never reached No. 1 | Ranks checked against TikTok Newsroom and press coverage (`data/list_origins.csv`) |
| TikTok sound pages (mobile app) | The fragment, its version, its sound name, and how the top videos used it | Screenshot of each sound page in `evidence/`, with the date checked |
| Full songs and lyrics (Genius) | Where the fragment sits in the song, and what the song is about | My reading, recorded as interpretation |
| Apple Music | Genre label and release dates | Release dates I looked up are in `data/verified_release_dates.csv` |

4 of the 50 selected songs had no findable TikTok sound page and are listed with the reason in `data/excluded_songs.csv`. Their absence is part of the data: one of them, "Alibi," was a No. 1 song and TikTok's No. 3 global song of 2024 (TikTok Newsroom, "Year on TikTok 2024," December 4, 2024).

## How cultural material became data

**1. Material → working representation.** For each song I opened its sound page in the TikTok mobile app (the website cannot search sounds), saved a screenshot, transcribed the circulating lyric, found where it falls in the full song, and noted how the top videos used it.

**2. Working representation → structured data.** I entered each song with `code/tiktok_data_entry.py`, a command-line tool that fills in title, artist and chart peak from the selection list and only accepts the fixed category options below.

**3. Revision (after Milestone 2).** I kept every original value and added revised values beside it, never over it:
- `code/build_v2_dataset.py` separates my original values from values Claude corrected, logs every changed cell (`data/ai_corrections_log.csv`), adds my own checks of release dates and the audit's chart peaks, and adds the list each song came from (`data/list_origins.csv`).
- I reviewed every song first coded `other` (`data/category_review.csv`) and added `tiktok_use_v2`.
- For 7 songs I coded the first five visible videos one by one (`data/video_observations.csv`).

## Main dataset: `data/tiktok_fragments_v2.csv`

One row per song, 46 rows.

| Field | Meaning |
|---|---|
| `item_id` | Number in my selection list (1–35 No. 1 songs, 36–50 year-end songs) |
| `selection_group` | `billboard_no1` or `tiktok_year_end` |
| `song_title`, `artist` | As released |
| `release_date_original` | The value I first entered (kept as entered, errors included) |
| `release_year_corrected` | Year after Claude's correction |
| `release_year_issue` | Problems found in my original value |
| `release_date_verified` | Release date I looked up on Apple Music (8 songs whose original value was wrong) |
| `chart_peak_original` | Peak on the TikTok Billboard Top 50 as I first entered it |
| `chart_peak_corrected` | Peak after Claude's correction |
| `chart_peak_archive` | Peak in the archived weekly charts (**use this one**); `not found` = never on the chart |
| `chart_weeks_archive` | Weeks on the archived charts |
| `first_week_at_no1`, `weeks_at_no1` | From my selection list (No. 1 songs only) |
| `tiktok_sound_name` | The sound's name as TikTok shows it (can differ from the title) |
| `sound_version` | Version that circulated (codebook) |
| `platform_genre` | Genre label with its source, e.g. `Pop (Apple Music)` |
| `viral_lyrics` | The short lyric heard in the TikTok sound |
| `song_section` | Where that lyric sits in the full song (codebook) |
| `original_theme` | What the full song is about · *my interpretation* |
| `tiktok_use` | How creators used the sound, first coding (v1) · *my interpretation* |
| `tiktok_use_v2` | Same, after reviewing `other` (**use this one**) · *my interpretation* |
| `meaning_shift` | Whether the use keeps the song's meaning (codebook) · *my interpretation* |
| `interpretation_note` | Why I coded the row this way |
| `evidence_file` | Screenshot of the sound page |
| `date_accessed` | Date I checked the sound page; codes describe that day |
| `correction_verified`, `correction_note` | Result of checking Claude's corrections |

## Codebook

**`song_section`:** `intro`, `verse`, `pre-chorus`, `chorus`, `post-chorus`, `bridge`, `outro`, `instrumental`, `multiple`, `unknown`.

**`sound_version`:** `original`, `sped up`, `slowed`, `remix`, `live`, `user upload`, `other`.

**`tiktok_use`** (v1 options, plus three added in v2):

| Code | The top videos mostly… |
|---|---|
| `dance` | perform a dance or dance challenge |
| `lip-sync` | mouth the lyric |
| `meme` | use the sound for a joke, prank, skit or challenge |
| `storytime` | tell a personal story over the sound |
| `transition` | use the beat for an outfit or edit transition |
| `aesthetic` | set mood footage, photography or scenery to it |
| `emotional` | share a sincere feeling, tribute or love for someone |
| `fan_edit` *(v2)* | edit film, TV, sports or performance clips to it |
| `family` *(v2)* | feature the creator's children or family |
| `mixed` *(v2)* | show no single dominant use |
| `other` *(v1 only)* | anything else; fully replaced in v2 |

**`meaning_shift`:**

| Code | Meaning |
|---|---|
| `aligned` | The use matches the song's meaning |
| `shifted` | Same mood, unrelated situation |
| `inverted` | The use contradicts the song's meaning |
| `unclear` | The top videos vary too much to judge |

**How I decided `meaning_shift`.** For each song I compared `original_theme` with what the top videos on its sound page were doing, and asked three questions in order.

1. Do the top videos share one main use? If not, the song is `unclear`.
2. Do the videos show the same situation the song is about? If so, it is `aligned`.
3. If the situation is different, do the videos keep the song's mood or turn it around? Keeping the mood is `shifted`, and turning it around is `inverted`.

| Code | Count | Example | Why |
|---|---|---|---|
| `aligned` | 18 | "BIRDS OF A FEATHER," Billie Eilish | A song about devotion, used for videos about loving someone |
| `aligned` | | "Forever Young," Alphaville | A song about youth and nostalgia, used for videos about the creators' own youth |
| `shifted` | 14 | "Maps," Yeah Yeah Yeahs | A song about longing, used for face-filter jokes and a dance. The playful energy stays, the love story is gone |
| `shifted` | | "What You Won't Do for Love," Bobby Caldwell | A song about devotion, used for transition videos. The smooth mood stays, the situation changes |
| `inverted` | 2 | "Beautiful Things," Benson Boone | A song about fearing the loss of someone, used to show off the creator's children and family |
| `inverted` | | "Disco," Surf Curse | A song about isolation and escapism, used for couples dancing together happily |
| `unclear` | 12 | "Espresso," Sabrina Carpenter | Dance challenges and live clips, with no main use to compare against |
| `unclear` | | "End of Beginning," Djo | A borderline case. The song is about moving on, and the videos show personal progress stories. They seemed close, but I could not decide between `aligned` and `shifted` |

Dance videos for songs about confidence or flexing, such as "SkeeYee," were coded `aligned`, because dancing performs the same bravado the lyrics describe. Someone who reads dance as a different situation from the lyrics could code these as `shifted`. That is the most common place where another coder might disagree with me.

## Video observations: `data/video_observations.csv`

35 rows: the first five visible videos on the sound pages of 7 songs, observed 2026-12-03. Fields: `obs_id`, `item_id`, `song_title`, `tiktok_sound_name`, `why_selected`, `video_position` (1–5), `observed_date`, `evidence_file`, `use_category` (codebook above), `evidence` (what the code is based on), `supports_song_level` (`supports` / `complicates`), `certainty` (`high` / `medium` / `low`), `note`.

For a `mixed` song, any video counts as support. "Like a Prayer" was recoded `mixed` because of these same videos, so its support is circular. "Beautiful Things" videos are coded `meme` by format but all show family members, so they support the song-level `family` code.

Screenshots of these 35 videos are **kept privately** and not published, because they show individual creators' faces and usernames. The `evidence` column records the basis for each code.

## Supporting files

| File | Contents |
|---|---|
| `data/song_list.csv` | The 50 selected songs, read by the entry tool |
| `milestone2/songs_to_collect.md` | Selection list with sources |
| `data/excluded_songs.csv` | The 4 songs with no sound page, and why |
| `data/list_origins.csv` | Every list each song appears on: list, year, geography, rank, source (70 rows) |
| `data/ai_corrections_log.csv` | Every cell Claude changed (145) and whether I verified it |
| `data/verified_release_dates.csv` | Release dates I looked up |
| `data/category_review.csv` | Suggested and decided `tiktok_use_v2` for the 14 songs first coded `other` |
| `data/tiktok_fragments.csv` | The dataset as submitted at Milestone 2 (kept for comparison) |

## Interpretive decisions

- **Selection by rule, not taste:** every No. 1 on the chart, plus year-end songs that never reached No. 1 as a contrast.
- **One row per song** records the fragment that circulated; the video dataset shows what that row condenses.
- **`other` was split, not deleted:** 10 of 14 `other` notes meant "no single use," so `mixed` was added; v1 stays in the data.
- **Corrections sit beside originals:** no value I collected was overwritten. Where Claude corrected a value, I checked it against Apple Music or the archived charts and recorded the result.
- **Codes are dated:** a sound page changes. "SkeeYee" was coded `dance` on 2026-10-27; on 2026-12-03, four of its first five videos were memes.

## Limitations

- `original_theme`, `tiktok_use` and `meaning_shift` are my interpretations; others could code the same videos differently.
- TikTok observations come from one U.S. account with a personalized feed.
- The video dataset covers 7 of 46 songs, enough to show variation, not to measure it.
- 4 selected songs could not be recorded because their sound pages could not be found.
- Two weekly charts (Oct. 19 and 26, 2024) are missing from the archive; peaks for songs charting then may be incomplete.
- Wikipedia (the source of the No. 1 list) is secondary, though the archive confirmed it.

## Reuse

- **License:** data and documentation under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), code under MIT; see the group [`LICENSE`](../../LICENSE). Lyrics and screenshots are not covered (below).
- `viral_lyrics` holds short lyric excerpts that remain under the songwriters' copyright; quote them for research and commentary, do not republish them in bulk.
- Screenshots in `evidence/` show TikTok's interface and video thumbnails; use them as evidence for this dataset, not as images to redistribute.
- Treat the interpretive fields as my judgments on the date in `date_accessed` or `observed_date`, not as labels.
- To rebuild the derived files: `python code/build_v2_dataset.py`; to rerun the figures: `notebooks/analysis.ipynb`; the audit has its own steps in `audit/README.md`.

**Cite as:** Jin, Darren (Hongju). *TikTok Song Fragments: Dataset and Audit*. IS 310 Group A2 repository, University of Illinois Urbana-Champaign, 2026.

**AI use:** see `ai-chat-log.md`.
