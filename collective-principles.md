# Sorting Sound: Collective Principles for Working With Music Data

**Group:** A2  
**Contributors:** Min Kim, Darren Jin, Rachel Tam, Fianna Sullivan  
**Repository:** https://github.com/CultureAsData-UIUC/is310-fall-2026-group-a2

> **Draft notes (delete before submitting).** Darren wrote the principle titles, claims and his own evidence. Each member adds their own evidence in the `[NAME]` spots, and the group fills the `[TEAM]` spots together.

## Purpose and Scope

These principles are for anyone who turns music into data by working with charts, credits, genre labels or platform pages, including students building a first music dataset and researchers who reuse chart or metadata archives. They come from four projects. Darren studied TikTok song fragments and audited the TikTok Billboard Top 50. [RACHEL: one sentence on your project.] [MIN: one sentence on your project.] [FIANNA: one sentence on your project.]

[TEAM: what falls outside these principles.]

## How We Developed These Principles

[TEAM: how the datasets, audits, readings and discussions led to these principles, with meeting dates from `group-work-log.md`, and where our projects differ.]

## Principle 1: Keep the Original Next to the Correction

**Claim:** When a value is corrected, checked or cleaned, keep the first value in its own column and record who changed it, how and why.

**Why it matters:** Music data passes through many hands, including platforms, mirrors, volunteer editors, AI tools and our own cleaning. If a correction overwrites the original, nobody can later check whether the correction was right.

**Evidence:** Darren asked Claude to clean his dataset. Rebuilding the history from Git showed 145 changed cells, 136 of them formatting and 9 of them values. He verified all 9 and moved them into separate columns beside his originals. The archived charts later found four wrong chart peaks that the cleaning had missed, which could only be seen because the originals were kept. [RACHEL] [MIN] [FIANNA]

**Recommended practice:** Add a new column for each corrected value, keep a log of every change, and note which source settled each disagreement.

**Limits or disagreement:** Keeping every version makes a dataset wider and harder to read. Formatting fixes such as spacing may not need their own columns, as long as the log records them. [TEAM]

## Principle 2: Decide What Counts as One Item Before You Count

**Claim:** Before counting songs, artists or plays, write down what one row stands for, because each source draws that line differently.

**Why it matters:** A chart, a credit database and a platform each decide whether a remix, a sped-up sound or a featured artist is the same thing as the original. Those decisions are rarely published, and they change what the totals mean.

**Evidence:** The TikTok Billboard Top 50 listed "Maps" by Yeah Yeah Yeahs as the original 2003 song for eight weeks at No. 1, although TikTok users were circulating a sped-up remix of one chorus line. The same chart listed "Like A Prayer (Choir Version)," a different recording, as its own entry. Liu and Taneja (2025) show how a single Billboard rank can merge very different audiences into one. [RACHEL] [MIN] [FIANNA]

**Recommended practice:** Define the unit of each dataset in its README, and record version, credit and source fields so that others can merge or split items differently.

**Limits or disagreement:** [TEAM]

## Principle 3: Treat Missing Data as Evidence

**Claim:** Record what is missing, where it went missing and why, instead of quietly dropping it.

**Why it matters:** Music platforms delete pages, archives miss weeks, and databases leave fields empty. What is absent often shows how a source works and whom it serves.

**Evidence:** Four of Darren's 50 selected songs had no TikTok sound page, including "Alibi," a No. 1 song and TikTok's No. 3 global song of 2024. He kept them in a separate file with the reason. Only 75 of the chart's 77 weeks survive in the Wayback Machine, and both missing weeks were No. 1 weeks for "Maps," known now only through Billboard's articles. [RACHEL] [MIN] [FIANNA]

**Recommended practice:** Keep excluded or missing items in their own file with the reason, and report how much of a source survives.

**Limits or disagreement:** [TEAM]

## Principle 4: Date Every Observation and Name the Layer You Read

**Claim:** Record when each value was observed and whether it came from the original source, a mirror, an archive or a secondary list.

**Why it matters:** Platform data changes week to week, and it is often read through intermediaries such as mirrors, Wikipedia or the Wayback Machine. A value without a date and a source layer cannot be checked again.

**Evidence:** Darren coded "SkeeYee" as a dance sound in October. By December, four of its first five videos were memes. His list of No. 1 songs came from Wikipedia, a secondary source, and only the archived chart pages confirmed it. Young (2022) shows that charts have long been a kind of metadata that culture is filed under, so a chart is itself a historical record with its own history. [RACHEL] [MIN] [FIANNA]

**Recommended practice:** Add an observed-date column and a source column to every dataset, and link to an archived copy of the page whenever possible.

**Limits or disagreement:** [TEAM]

## Principle 5: Show the Evidence Behind Every Interpretive Category

**Claim:** When a category requires judgment, such as a genre, a use or a meaning, mark it as an interpretation and record the evidence behind each decision.

**Why it matters:** Genre and use labels look like facts in a spreadsheet, but they are judgments. Without the evidence, another researcher cannot agree or disagree with them.

**Evidence:** Darren's first coding put 14 songs in `other`. Rereading his notes showed that 10 of them meant "no single use," so he added `mixed`, `fan_edit` and `family`. He then coded 35 videos one by one, recording the evidence and his certainty for each. His use categories were adapted from Sadler (2022). [RACHEL] [MIN] [FIANNA]

**Recommended practice:** Keep a codebook with definitions and examples, add an evidence or notes field next to each interpretive field, and revise categories openly instead of replacing them.

**Limits or disagreement:** Recording evidence for every row takes time. A carefully chosen subset may be enough to show what a category hides. [TEAM]

## Contributions

Darren drafted the principle titles, claims, recommended practices and his own evidence. [TEAM: who wrote, reviewed and revised the other parts.] The dated history of the project, individual contributions and the division of labor are in [`Group A2/group-work-log.md`](Group%20A2/group-work-log.md).

## Works Cited

Liu, A. Y., & Taneja, H. (2025). Visibility of K-pop in the U.S.: Global rankings, "audience mis-aggregation," and mainstream attention to niche genre. *Convergence, 31*(3), 862–881. https://doi.org/10.1177/13548565251320755

Sadler, O. (2022). Defiant amplification or decontextualized commercialization? Protest music, TikTok, and social movements. *Social Media + Society, 8*(2). https://doi.org/10.1177/20563051221094769

Young, L. C. (2022). Film box office charts and the metadata of culture. Transcript Verlag. https://doi.org/10.1515/9783839455616-003
