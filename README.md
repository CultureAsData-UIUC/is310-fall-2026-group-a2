# How Platforms and Institutions Categorize Music

**IS 310 Culture as Data · Fall 2026 · Group A2**  
School of Information Sciences, University of Illinois Urbana-Champaign  
Min Kim · Darren Jin · Rachel Tam · Fianna Sullivan

This repository holds Group A2's final projects. Each of us built a music dataset and audited an existing source of music data, and together we wrote a set of principles for anyone who turns music into data.

## Our shared topic

Our cultural data type is **published music data**, the charts, credit databases, platform pages and maps that sort music into genres, rankings and other categories. We asked how platforms and institutions organize music this way, and what each category leaves out. Our four projects look at a TikTok chart, a music credit database, Spotify's country and Global charts, and a historical map of jazz clubs.

## Collective principles

From our four projects we wrote five principles. The full document, with evidence from each project and the limits of each principle, is in [`collective-principles.md`](collective-principles.md).

1. Keep the original next to the correction
2. Decide what counts as one item before you count
3. Treat missing data as evidence
4. Date every observation and name the layer you read
5. Show the evidence behind every interpretive category

## Individual projects

| Member | Project | Data essay | Dataset | Start here |
|---|---|---|---|---|
| Darren Jin | TikTok song fragments and an audit of the TikTok Billboard Top 50 | [data-essay.qmd](Milestone%204/Darren/data-essay.qmd) | [tiktok_fragments_v2.csv](Milestone%204/Darren/data/tiktok_fragments_v2.csv) | [README](Milestone%204/Darren/README.md) |
| Rachel Tam | Pop and hip-hop collaborations and an audit of the MusicBrainz API | [data-essay-template.qmd](Milestone%204/Rachel/data-essay-template.qmd) | [music_collaborations_dataset.csv](Milestone%204/Rachel/data/music_collaborations_dataset.csv) | [README](Milestone%204/Rachel/code/README.md) |
| Min Kim | When a hit becomes "global" on Spotify's country and Global charts | [data-essay.md](Milestone%204/Min/data-essay.md) | [chart_verification.csv](Milestone%204/Min/data/chart_verification.csv) | [README](Milestone%204/Min/README.md) |
| Fianna Sullivan | Jazz styles in Greenwich Village, the East Village and NoHo clubs, and an audit of an interactive jazz map | [FIANNA: add essay link] | [Jazz_Map_1930_1980.csv](Milestone%204/Fianna/Jazz_Map_1930_1980.csv) | [README](Milestone%204/Fianna/README.md) |

Each project folder holds the dataset, the audit data and code, a notebook or analysis script, documentation, and an AI use statement.

## How the repository is organized

```
README.md                   this overview
LICENSE                     license for the whole repository
collective-principles.md    our five principles, with evidence from each project
Group A2/
  README.md                 Milestone 1 group essay collection on music digitization and access
  group-work-log.md         who did what, and the decisions we made together
Milestone 1/                planning documents and instructor feedback
Milestone 2/                each member's first dataset and audit plan, kept as a record
Milestone 4/                final projects, one folder per member
  Darren/  Fianna/  Min/  Rachel/
```

Milestone 2 folders are kept unchanged so the growth from our first drafts to our final work stays visible.

## Reuse guidelines

- **License.** Data and documentation are shared under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), and code under the MIT License. See [`LICENSE`](LICENSE). Please credit IS 310 Group A2 and the member whose project you use.
- **What the license does not cover.** Song lyric excerpts, screenshots of TikTok and other platforms, archived chart pages and third-party datasets belong to their owners.
- **Start from each project's README.** It explains the sources, fields, categories and limits of that dataset, and how to rerun its code.
- **Read interpretive fields as judgments.** Genre, style, use and meaning labels were assigned by one person on a recorded date. Each project documents how those decisions were made.
- **Check dates and sources before comparing.** Platform data changes over time, and several of our sources are mirrors or archives of pages that no longer exist.

## How we worked

We coordinated through our group Discord channel and a shared Google Doc. Each member led one project, and shared work such as the planning document, folder structure, license, collective principles and presentation was divided among us. Contributions and decisions are recorded in [`Group A2/group-work-log.md`](Group%20A2/group-work-log.md) and in the commit history.

## Team

| Name | Final project | GitHub |
|---|---|---|
| Min Kim | Spotify country and Global charts | [@lunana-7](https://github.com/lunana-7) |
| Darren Jin | TikTok song fragments and the TikTok Billboard Top 50 | [@ajjin513](https://github.com/ajjin513) |
| Rachel Tam | Pop and hip-hop collaborations in MusicBrainz | [@rtam721](https://github.com/rtam721) |
| Fianna Sullivan | Jazz clubs on an interactive map | [@fiannasullivan](https://github.com/fiannasullivan) |

Aoife and Mazen Aleem contributed to the Milestone 1 essay collection.
