# National music charts on YouTube and Spotify, 43 countries, May 2018 to October 2026

Data and code for the article 'Same platforms, different charts: divergence and reconvergence in national music charts, 2018 to 2026' (Güncel Gürsel Artıktay, Department of Musicology, State Conservatory, Harran University, Şanlıurfa, Türkiye; artiktay@harran.edu.tr; ORCID 0000-0002-1874-4505). Version 1.0.1, 25 October 2026 (see Changes at the end).

The record contains the complete weekly YouTube 'Top Songs' Top 100 charts of 43 countries and the global chart for the 442 weeks ending 3 May 2018 to 15 October 2026 (1,900,751 national positions and 44,200 global positions, 120,015 distinct songs), the weekly Spotify Top 200 charts for 37 of the countries and the global chart (all weeks for Türkiye and the global chart, every fourth week for the others), the home country assigned to every song and the Wikidata matches behind it, the 500 song validation sample with its independent coding and sources, every derived table used in the article, and the code.

## Sources and provenance

- YouTube Charts, weekly 'Top Songs' by country (charts.youtube.com). Retrieved in October 2026 with a browser based script that requested every country week from the data service behind the chart interface and stored the chart as listed: video identifier, title, credited artists and their artist identifiers, release date, songwriters and producers where given, rank, previous rank, weeks on chart and weekly views. Chart rules are described by YouTube at support.google.com/youtube/answer/9014376.
- Spotify Charts, weekly Top 200 by country (charts.spotify.com), retrieved in the same way in October 2026 (track identifier, title, artists and artist identifiers, rank, previous rank, peak, weeks on chart, streams).
- Wikidata (October 2026): artists matched through the Freebase and Google Knowledge Graph identifiers that YouTube attaches to artist channels (P646, P2671) and, for Spotify, through the Spotify artist identifier (P1902); country from citizenship (P27), place of birth (P19), country of origin (P495) or place of formation (P740).
- World Bank, World Development Indicators (2026): population, GDP per capita at purchasing power parity, internet users, net migration, GDP.
- Region, main language, English official status and approximate worldwide speaker numbers of the main language: coded by the author (language.csv).

Known data features, documented in the article (note 1): in 4,550 of the 1.9 million YouTube positions the same video identifier appears twice in a country week at two ranks; keys beginning with 'T:' are track identifiers of songs listed without a video (11,462 positions), and 84 positions carry an empty identifier ('T:' alone); 8,879 positions share a rank with another position (ties, mostly in Iceland and Luxembourg). The tables reproduce the charts as published; the analysis code treats these cases as described in the article.

## Files

Chart positions (gzipped CSV, UTF-8, one row per chart position)

- youtube_top100_positions_YYYY.csv.gz (2018 to 2026): cc (ISO 3166-1 alpha-2 country code in lower case, 'global' for the global chart), week_end (Thursday ending the chart week), rank, prev_rank, weeks_on_chart, views (weekly views as published), key (YouTube video identifier), title, artists (credited artists separated by ' | ', first is the lead artist), release_date.
- spotify_top200_positions_YYYY.csv.gz (2018 to 2026): cc, week_end, rank (1 to 200), prev_rank, peak, appearances, streams, entry_status, track_id (Spotify track identifier), title, artists, artist_uris (Spotify artist URIs separated by ' | '), release_date. Weeks are sampled every fourth week (111 weeks) except for Türkiye and the global chart (all 442 weeks); South Korea, Nigeria and Ukraine begin after May 2018. The article truncates these charts to the Top 100.
- youtube_songs_metadata.csv.gz: one row per distinct song key on the national and global charts (121,256 keys, 120,015 of them on the national charts): title, artists, artist_ids (YouTube artist identifiers in the same order as artists), release_date, songwriters, producers.

Home country assignment

- song_home.csv.gz: one row per distinct YouTube song. home_song: home country used in the article (hybrid assignment); home_artist: home country of the lead artist; home_source: 'wikidata', 'manual' (the three KPop Demon Hunters acts, see home_overrides.csv) or 'chart' (inferred from the charts); n_countries and total_weeks: charts and weeks on which the song appears; lead and lead_id: lead artist and identifier; home_song_chart: the chart only assignment (every song assigned by the chart rule), used as a robustness variant.
- artist_country.csv: the 11,612 YouTube artist identifiers matched to Wikidata: id, qid, label, country, country_prop (the Wikidata property that supplied the country), human (person or group), languages (Wikidata language items).
- home_overrides.csv: manual corrections (platform, id, country, label, reason).
- spotify_derived_tables.zip: sp_artist_country.csv (Spotify artist identifiers matched to Wikidata), sp_country_week.csv (weekly local share, global hit share and Jaccard with the global chart on Spotify), sp_pairwise_similarity.csv, sp_tr_weekly.csv, sp_vs_yt_*.csv (platform comparison tables), results.json.

Country measures and covariates

- country_week.csv.gz: for every country week on YouTube: local_share_song (share of positions held by songs whose home country is the chart country), local_share_artist, local_views_share_song (weighted by views), global_hit_share (share of positions held by songs in the global Top 100 the same week), total_views, gini (concentration of views), top10_share, n_lead (distinct lead artists), new_entries, median_weeks, median_age (days since release), share_gt2y (catalogue share: songs more than two years old), collab (share of collaborations), jaccard_global and common_global (overlap with the global Top 100), year, region, lang (region and main language as coded for the article, in Turkish in this file).
- country_year.csv and country_summary.csv: the same measures averaged by country year and over the whole period.
- pairwise_similarity_weekly.csv.gz: Jaccard coefficient and number of common songs for every pair of countries (a, b) and week; pairwise_similarity_yearly.csv: yearly means.
- worldbank.csv: iso3, year, SP.POP.TOTL (population), NY.GDP.PCAP.PP.KD (GDP per capita, PPP, constant), IT.NET.USER.ZS (internet users, per cent), SM.POP.NETM (net migration), NY.GDP.MKTP.CD (GDP, current US dollars).
- language.csv: cc, iso3, country name (Turkish), main_language (Turkish name), english_official (0 or 1), main_language_speakers_m (approximate worldwide first and second language speakers, millions), region (Turkish). English equivalents are given in Supplementary Table S1 of the article.

Analysis outputs

- analysis_outputs_ext.zip: sigma and beta convergence tables, block (language and region) similarity series, period similarity matrices (simmat_*.csv), reach tables, panel data (panel_country_year.csv), global hit composition tables, Türkiye export and import tables, results.json.
- analysis_outputs_robust.zip: the robustness analyses added at revision: Wikidata coverage by year, local share on matched positions, global hit measures under alternative definitions, break date sensitivity (supf_*.csv), bloc decomposition by language group, foreign composition of selected charts, Türkiye destination and source tables, trends_table.json, results.json and results2.json.

Validation sample

- validation_sample.zip: kodlama_ornegi_500.xlsx (the 500 song sample as given to the coders, with the coding instruction in the Yonerge sheet; coding_instruction.txt gives the instruction with an English translation); kodlama_anahtar_500.csv (the algorithm's assignment, kept separate from the coders); agent_batches/ and agent_coded/ (the ten batches of fifty songs and the coding returned for each, with a source address for every song); bagimsiz_kodlama_500.csv (the independent coding assembled from the batches); dogrulama_sonuclari.csv and .xlsx (row by row comparison with the algorithm; eslesme = agreement); insan_kontrol_100.xlsx (the subsample of 100 songs reviewed by the author: all disagreements or uncertain cases and 35 random agreements; the review is recorded as an approval of the subsample as a whole), validation_author_check.json (added in version 1.0.1: the author's check of all 500 codes against their recorded sources, with no corrections); validation_results.json (agreement rates, confidence intervals, kappa, by source and by confidence). Column names in these files are in Turkish: liste_ulkesi (chart country), baslik (title), sanatcilar (artists), bas_sanatci (lead artist), cikis_yili (release year), atama_kaynagi (assignment source), algoritma_ulke (algorithm country), liste_tabanli_ulke (chart only country), kodlanan_ulke (coded country), eslesme (agreement), guven (confidence: yuksek high, orta medium, dusuk low), sarki_dili (language), diaspora (country of origin for artists of migrant origin), tur (genre), kaynak (source), not (note).

Raw packages

- raw_youtube_packages_part1of4.zip to part4of4.zip and raw_spotify_packages_part1of3.zip to part3of3.zip: the chart data as retrieved, one gzipped tab separated text package per country (format described in FORMAT.txt inside each package set, in Turkish; the header of code/parse_multi.py describes the same format in English). The CSV tables above were produced from these packages.

Code

- code.zip: parse_multi.py (raw packages to tables), analyze_multi.py (measures; HOME_MODE=chart gives the chart only assignment), analyze_ext.py (convergence, blocs, panel, clustering, Türkiye), wd_parse.py (Wikidata matching), sp_parse.py and sp_analyze.py (Spotify), make_validation_sample.py, validate_eval.py and kappa.py (validation), robustness.py and robustness2.py (revision analyses), figs_extra.py and fig_article.py (figures), build_report.js and build_article.js (report and manuscript generation from the tables), article/part1.md to part3.md (manuscript source). The scripts were run in a single working directory and contain its absolute path (base = '/home/claude/ytcharts/multi'); to rerun them, set this variable to your own directory with the subfolders txt/ (decompressed YouTube packages), sp_txt/ (decompressed Spotify packages), covariates/ (artist_country.csv, sp_artist_country.csv, home_overrides.csv, worldbank.csv, language.csv) and out/. Python 3 with pandas, numpy, statsmodels, scipy, matplotlib and pyarrow; Node.js with the docx package for the document builders.

## Licence

Data and documentation: Creative Commons Attribution 4.0 International (CC BY 4.0). Code: MIT licence. The chart listings reproduce rankings published by YouTube and Spotify; users should respect the platforms' terms of use when redistributing them.

## Citation

Artıktay, G. G. 2026. National music charts on YouTube and Spotify, 43 countries, May 2018 to October 2026: weekly chart positions, home country assignments, validation sample and code (version 1.0.1). Zenodo. [DOI of this record]

## Declaration

The retrieval and analysis scripts were written with the assistance of Claude (Anthropic; model claude-fable-5-1, October 2026); the codes of the validation sample were drafted with Claude-based agents working from public sources and a written protocol, and the author checked all 500 codes against their recorded sources and approved them. The author designed the study, checked the data and analyses, and is responsible for the content.

## Changes

Version 1.0.1 (25 October 2026): added validation_author_check.json, which records the author's check of all 500 validation codes against their recorded sources (no corrections), and updated this README accordingly. All other files are unchanged from version 1.0.0.
