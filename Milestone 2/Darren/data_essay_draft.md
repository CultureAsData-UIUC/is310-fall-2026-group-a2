# Wait, They Don't Count You Like I Count You: TikTok Fragments and the Chart That Reassembled Them

*Darren (Hongju) Jin · IS 310 Final Data Essay · DRAFT*

> **Draft notes (delete before submitting):** Move this text into the course data essay template. Sections marked **[YOU]** need your own words: they describe your experience, and the essay should sound like you. Read Young (2022) before keeping the sentence that cites it. Word count excludes tables, captions and references.

## A song in two places

In October 2024, "Maps," a 2003 love song by Yeah Yeah Yeahs, was the No. 1 song on the TikTok Billboard Top 50. On TikTok, though, almost nobody was playing "Maps." They were playing a sped-up remix of one line from its chorus, "Wait, they don't love you like I love you," under a dance and a face-filter joke. Billboard's own coverage said the song's "chief driver is a dance, often set to a sped-up version of the tune," and that "a variety of different mixes" existed. The chart listed none of them. It listed "Maps," by Yeah Yeah Yeahs.

This essay is about the distance between those two records. I built a dataset of the fragments of 46 songs that circulated on TikTok, then audited the chart that ranked those songs. My argument is that the chart and my dataset do opposite things to the same material. TikTok breaks a song into a reusable sound; the chart folds every version of that sound back under the original title and artist. Each step is a category, and each category hides what the step before it could see.

## Making the dataset

My selection rule came from the chart itself: all 35 songs that reached No. 1 on the TikTok Billboard Top 50 between September 2023 and March 2025, plus 15 songs from TikTok's own year-end lists that never reached No. 1. I could record 46; four had no findable sound page, which I treat as data, not as a gap (more below).

For each song I opened its TikTok sound page in the mobile app, saved a screenshot, transcribed the fragment, and located it in the full song. That was the first transformation, from cultural material to a working representation. The second turned those notes into fields with a command-line tool I wrote, which limits category fields to fixed options: where the fragment sits in the song (`song_section`), whether it is the original or a remix, what the song is about (`original_theme`), how creators use it (`tiktok_use`), and whether that use keeps the song's meaning (`meaning_shift`: aligned, shifted, inverted or unclear).

The last three fields are interpretations, and I record them as mine. I adapted the use categories from Sadler's (2022) study of a protest song on TikTok, which traced how its political meaning thinned into dance clips and memes as it spread. My songs are mostly not political, but the movement Sadler describes, from a song's meaning to a sound's use, is the one I was trying to capture.

The first pattern surprised me: the viral fragment is usually not the chorus. Only 16 of 46 fragments come from a chorus; 15 come from an intro and 13 from a verse. A song's most repeatable part, on TikTok, is not necessarily the part its writer built to be repeated.

## Where one row per song broke

My first coding put 14 songs in `other`, more than any real category. Rereading my own notes, I found that 10 of those 14 said the same thing: the top videos used the sound in very different ways. `other` had been doing two jobs, "a use I had not named" and "no single use." I split them: a new `mixed` code for the second, and two new codes, `fan_edit` and `family`, for the first. Ten of the eleven songs now coded `mixed` are also coded `unclear` for meaning shift. When a sound has no dominant use, I usually could not say whether its meaning changed, so the two fields were never fully independent.

To see what a song-level code hides, I added a small video-level dataset: the first five visible videos on the sound pages of seven songs, each coded separately with my evidence and certainty (`data/video_observations.csv`). Two results changed how I read my own data.

"Beautiful Things" by Benson Boone is a song about fearing the loss of someone you love. All five videos showed creators doing challenges with their children or husbands. I had coded this song `inverted`, and the videos supported it completely: a song about the dread of losing someone had become a soundtrack for showing off the people one has.

"SkeeYee," by contrast, I had coded `dance` in October. In December, four of its first five videos were memes. Nothing about my October coding was wrong; the sound page had changed underneath it. A song-level code is a snapshot of one day, which is why every row carries the date I checked it. **[YOU: one or two sentences on what watching these videos was like, or what you would do differently.]**

![Bar chart comparing my first and revised tiktok_use codes; the 14 songs in other become 11 mixed, 2 fan_edit and 1 family.](figures/fig1_tiktok_use_v1_v2.png)

*Figure 1. `tiktok_use` before (v1) and after (v2) review. Most of `other` meant "no single use." Source: `analysis.ipynb`.*

## Auditing the chart

The chart was my source of songs, so I audited it as a dataset. Billboard discontinued it in March 2025, so I rebuilt it from the Wayback Machine: a Python script asked the archive for every capture of the chart's pages (408), downloaded one per week, and parsed the ranks. 75 of the chart's 77 weeks survive, giving 3,750 entries. The charts dated October 19 and October 26, 2024 are gone.

Those two missing weeks are not random. They are two of the eight weeks "Maps" spent at No. 1. The archive shows six; Billboard's articles, which mention "Maps" leading the chart "dating back to the Oct. 19 ranking," supply the rest. A record of what TikTok made popular now depends on a non-profit's crawler and on journalism that happens to repeat the numbers.

![Timeline of the 77 weekly charts; 75 are archived and the weeks of Oct. 19 and Oct. 26, 2024 are missing.](figures/fig2_archived_weeks.png)

*Figure 2. Weekly TikTok Billboard Top 50 charts that survive in the Wayback Machine. Source: `audit/data/chart_weeks.csv`.*

![Line chart of the weekly rank of Maps from October 2024 to January 2025, with the two missing No. 1 weeks shown as hollow markers.](figures/fig3_maps_run.png)

*Figure 3. "Maps" on the chart. Hollow markers are weeks with no archived chart, where Billboard's articles report it at No. 1. Source: `audit/data/chart_entries.csv`.*

The audit also checked my own data, and it found errors. Wikipedia's list of No. 1s, which chose my core songs, matched the archive for all 35 songs. My `chart_peak` field did not: 11 of the 46 recorded values were wrong, all among the comparison songs. Seven were recorded as `1` for songs chosen precisely because they never reached No. 1. Earlier, I had asked Claude to clean the dataset, and it replaced those seven with `unknown`, which was right, but it left four other errors untouched: "Gata Only" and "La Diabla," which I had recorded as never charting, peaked at 5 and 7. My instructor asked whether I had checked the AI's corrections. Rebuilding my history from Git, I found that of 145 changed cells, 136 were formatting and 9 changed values. I verified all of them, kept my originals beside them in separate columns, and let the archive settle the peaks. The archive was the only source that caught what both of us missed.

## What the chart could not see

Liu and Taneja (2025) argue that Billboard's Social 50 chart did not simply measure an audience; by collapsing engagement from very different fanbases into one rank, it constructed one. The TikTok chart does something similar to songs. Its published method is "a combination of creations, video views, and user engagement." No numbers or weights were ever published, so the chart can be compared with other records, not checked.

What it shows is rank, title and artist, which assumes the unit of popularity is a song. My data says the unit was a sound: a chorus line, sped up, attached to a joke. "Maps" spread as a remix but charted as the original; "Like A Prayer (Choir Version)," a different recording, charted on its own. As far as I can tell, the chart merged versions of a recording and separated different recordings. I found no published rule, so this is an inference from two cases.

The chart also measured a particular window of time. "Collide" and "Her Way" were TikTok's No. 1 and No. 3 U.S. songs of 2023, and "Pretty Little Baby" was its top song of 2025, but none of them ever appears on the chart: they peaked before it launched or after it ended. Year-end lists count a whole year of creations; the chart counted single weeks. Seven of my 14 year-end songs ended up `mixed`, against 4 of 32 chart No. 1s. With so few songs this is a tendency, not a finding, but it suggests that a weekly No. 1 rewards one trend rising fast, while a yearly list rewards a sound many people use in many ways.

Young (2022) traces how charts became a kind of metadata that culture is filed under. **[YOU: after reading Young, add one sentence connecting his history of film box office charts to the TikTok chart, or replace this paragraph's first sentence.]** For my project, the chart is the metadata that outlived the thing it described. "Alibi" reached No. 1 on the chart and No. 3 on TikTok's global list for 2024, but by the time I looked, its sound page could not be found. The chart remembers a song TikTok no longer shows.

## Limits

My TikTok observations come from one U.S. account with a personalized feed, so the "first five videos" are not a neutral sample. Seven songs and 35 videos are enough to show that song-level codes condense real variation, not to estimate how much. I did not publish screenshots of those 35 videos, because they show individual creators' faces and usernames; the `evidence` column records what each classification is based on, and the screenshots stay with me. The interpretive fields are mine, and someone else watching the same videos could code them differently; the codebook and the evidence column are there so they can disagree with me specifically. Two weeks of the chart are lost, and the chart's own inputs were never public.

## Using this work

The dataset, codebook, video observations, AI-correction log and audit scripts are in our group repository (`Milestone 2/Darren/`). Interpretive fields should be read as my judgments, with the date each was made. The archived chart pages are not redistributed, but every chart row links to its Wayback capture, and `collect_wayback.py` rebuilds them. **[YOU: add the license and reuse terms the group chooses.]**

**[YOU: a closing paragraph, 3–4 sentences, in your own voice: what you think a chart is now, after building one back from fragments.]**

## References

DeNora, T. (2000). *Music in everyday life*. Cambridge University Press. *(optional: cite only if used in the text)*

Liu, A. Y., & Taneja, H. (2025). Visibility of K-pop in the U.S.: Global rankings, "audience mis-aggregation," and mainstream attention to niche genre. *Convergence, 31*(3), 862–881. https://doi.org/10.1177/13548565251320755

Sadler, O. (2022). Defiant amplification or decontextualized commercialization? Protest music, TikTok, and social movements. *Social Media + Society, 8*(2). https://doi.org/10.1177/20563051221094769

Young, L. C. (2022). Film box office charts and the metadata of culture. Transcript Verlag. https://doi.org/10.1515/9783839455616-003

Billboard. (2024, December 12). Yeah Yeah Yeahs' "Maps" back at No. 1 on TikTok Billboard Top 50. https://www.billboard.com/music/chart-beat/yeah-yeah-yeahs-maps-number-1-tiktok-billboard-top-500-8-weeks-1235851369

TikTok. (2023, September 14). TikTok and Billboard partner to launch the TikTok Billboard Top 50 chart. https://newsroom.tiktok.com/tiktok-billboard-top-50-chart?lang=en
