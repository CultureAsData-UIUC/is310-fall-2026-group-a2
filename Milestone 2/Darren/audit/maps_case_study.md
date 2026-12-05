# Case study: "Maps" on the TikTok Billboard Top 50

*Working notes for the audit write-up and data essay. Chart positions come from `data/chart_entries.csv`; quotations are from the sources listed at the end.*

## Why this song

"Maps" (Yeah Yeah Yeahs, 2003) is the clearest case in my dataset of a chart turning a TikTok **sound** back into a **song**:

- On TikTok, the sound that spread was a sped-up remix of one line of the chorus ("Wait, they don't love you like I love you"). My dataset records it as `sound_version = remix`, `song_section = chorus`.
- On the chart, the entry is simply "Maps, Yeah Yeah Yeahs": the 2003 recording's title and credit, with no sign of the remix.
- The two weeks missing from the Wayback Machine (2024-10-19 and 2024-10-26) fall inside its run at No. 1.

## Its run, from the archived charts

| Chart week | Rank |
|---|---:|
| 2024-10-05 | 20 |
| 2024-10-12 | 1 |
| 2024-10-19 | *no archived chart* |
| 2024-10-26 | *no archived chart* |
| 2024-11-02 | 1 |
| 2024-11-09 | 1 |
| 2024-11-16 | 1 |
| 2024-11-23 | 1 |
| 2024-11-30 | 10 |
| 2024-12-07 | 5 |
| 2024-12-14 | 1 |
| 2024-12-21 | 7 |
| 2024-12-28 | 5 |
| 2025-01-04 | 13 |
| 2025-01-11 | 24 |

The archive shows 6 weeks at No. 1; Wikipedia says 8. Billboard's own coverage closes the gap: it reported that "Maps" and "Forever Young" had been Nos. 1 and 2 "dating back to the Oct. 19 ranking," and that "Maps" reigned for seven weeks from Oct. 12 to Nov. 23. So the two missing weeks were No. 1 weeks, and the archive alone undercounts the song's run. Billboard's Dec. 14 article also describes the drop to No. 10 and the return 5-1, which matches the archived ranks above.

## What Billboard says the chart measures

- "a combination of creations, video views, and user engagement by the U.S. TikTok community," released weekly (TikTok's launch announcement, Sept. 14, 2023).
- Each chart reflects one week of activity (e.g., "Dec. 2-8" for the Dec. 14 chart).
- "Activity on TikTok is not included in Billboard charts except for the TikTok Billboard Top 50." This chart is the only place where TikTok use counts at Billboard.

What the published chart does **not** show: the number of creations or views, how the three inputs are weighted, or which version of a song produced the activity. A reader of the chart page sees only rank, title, artist and weeks.

## How versions were handled

- Billboard's own article on the Dec. 14 chart says the song's "chief driver is a dance, often set to a sped-up version of the tune," and that "a variety of different mixes of the song, including a Jersey club one, also exist." All of that activity appears on the chart as one entry: "Maps," credited to Yeah Yeah Yeahs.
- Contrast: "Like A Prayer (Choir Version)" by I'll Take You There Choir charted as its own entry, separate from Madonna's recording.
- My reading (an inference, not a stated rule): remixes and speed changes of the same recording were folded into the original, while a different recording (a cover) charted separately. I did not find a published rule for this chart. On Billboard's main charts, remixes that meet certain parameters are counted together with the original song (NPR, 2019).

## What my dataset adds

| Field | Value |
|---|---|
| `tiktok_sound_name` | Maps |
| `sound_version` | remix |
| `song_section` | chorus |
| `original_theme` | longing, love, insecurity |
| `tiktok_use_v2` | meme |
| `meaning_shift` | shifted |
| `interpretation_note` | most top videos use it for funny face effects and dancing |
| `date_accessed` | 2026-11-01 |

The chart says a 2003 love song by Yeah Yeah Yeahs was the most popular song on U.S. TikTok for eight weeks. My record says the thing that circulated was a sped-up remix of one chorus line, used mostly for jokes and a dance. Both are true; the chart can only say the first.

## Points for the essay

1. **The chart reassembles the song.** TikTok breaks a song into a sound; the chart folds every version of that sound back under the original title and artist, so the remix, the chorus line and the meme use disappear from the record.
2. **The archive is incomplete in the places that matter.** Two of Maps' No. 1 weeks survive only as sentences in Billboard articles, not as charts.
3. **The measure is not published.** "Creations, video views and user engagement" are named but not weighted or reported, so the chart cannot be checked, only trusted or compared.

## Sources

- TikTok Newsroom, "TikTok and Billboard Partner to Launch the TikTok Billboard Top 50 Chart" (Sept. 14, 2023). https://newsroom.tiktok.com/tiktok-billboard-top-50-chart?lang=en
- Billboard, "Yeah Yeah Yeahs' 'Maps' Back at No. 1 on TikTok Billboard Top 50" (Dec. 12, 2024). https://www.billboard.com/music/chart-beat/yeah-yeah-yeahs-maps-number-1-tiktok-billboard-top-500-8-weeks-1235851369
- Billboard, "Beyoncé's 'Diva' Nears No. 1 on TikTok Billboard Top 50" (Nov. 2024). https://www.billboard.com/music/chart-beat/beyonce-diva-top-5-tiktok-billboard-top-50-chart-1235835413
- Know Your Meme, "Wait, They Don't Love You Like I Love You." https://knowyourmeme.com/memes/wait-they-dont-love-you-like-i-love-you
- NPR, "The Remix Race: Why It Pays To Release Songs More Than Once" (July 18, 2019). https://www.npr.org/2019/07/18/743121439/lil-nas-x-old-town-road-billie-eilish-bad-guy-remix-billboard-charts
