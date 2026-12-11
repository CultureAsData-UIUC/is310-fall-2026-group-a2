## Music Collaborations and MusicBrainz Audit

**By**: Rachel Tam
**Course**: IS 310 (Fall '26)
**Group**: A2


**Overview of the Project**

This project investigates pop artists' collaborations with hip-hop, rap, and R&B musicians from 2010 to 2025. It looks at how record labels, release years, song versions, and artist credits reflect these collaborations.

This research investigates how music categorizing, metadata architecture, and computational approaches can affect the representation of musical collaborations by building a customized dataset and doing a manual and automated audit of MusicBrainz.

**Research Question**

What effects does MusicBrainz's classification and organization of music metadata have on the representation and interpretation of musical collaborations?


**Datasets**
| Dataset | Description |
| :--- | :--- |
| music_collaborations_dataset.csv | Custom dataset containing 57 songs and 13 columns. |

| musicbrainz_audit.csv | Manual audit examining three songs across nine releases.|

| musicbrainz_coverage.csv | Supporting MusicBrainz coverage audit. |

|musicbrainz_full_audit.csv | Automated audit comparing the original dataset with metadata retrieved through the MusicBrainz API. |

All datasets can be found in the data/ folder.

**Computational Process**

Python was used to retrieve, organize, and compare metadata from MusicBrainz. Pandas was used for data processing, while Altair was used to visualize the audit results.

The automated audit examines:

* MusicBrainz entity types

* Artist credit matches

* Release year matches

* Record label matches

* Artist credit matches across different entity types

The supporting Python scripts and Jupyter Notebook can be found in the code/ folder.

**Reproducing the Project** 

The following Python libraries are required:

* pandas

* requests

* altair

* jupyter

Install the required libraries:

    pip install pandas requests altair jupyter

To reproduce the automated audit, navigate to the code/ folder and run:

    python musicbrainz_full_audit.py

To explore the visualizations and analysis, open analysis.ipynb and run the notebook cells.

Key Findings

* Of the 57 MusicBrainz links, 36 were release groups, 14 were recordings, and 7 were releases.

* Both artist credits matched for 48 songs, while five required further review and four had no artist credits retrieved.

* Differences in entity types, song versions, and artist name formatting influenced the results of the automated audit.

**Limitations**

The dataset does not represent all musical collaborations between 2010 and 2025 and primarily focuses on English-language or US-based collaborations. Additionally, differences in metadata availability and exact string matching may affect the audit results.

A failed match does not necessarily indicate incorrect or missing information within MusicBrainz.

**Data Source** 

* [MusicBrainz](https://musicbrainz.org/)
* [MusicBrainz API Documentation](https://musicbrainz.org/doc/MusicBrainz_API)

**AI Disclosure**

ChatGPT was used to assist with Python programming, debugging, data visualization, and writing organization. The outputs were reviewed and interpreted throughout the project.

**License**

This project follows the licensing terms established by IS 310 Group A2.

* Code: MIT License

* Original data, documentation, and visualizations: CC BY 4.0

See the repository license for additional information. Third-party materials remain subject to their original rights and licensing terms.

