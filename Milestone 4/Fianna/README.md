The dataset I made is attempting to analyze the changes in jazz style in jazz clubs around Greenwich, NoHo, and the East Village from this interactive map:
https://www.peoplesles.org/jazz-map-of-greenwich-village-the-east-village-and-noho/

What each field represents

The ID is the number of the entry
The name is the name of the entry
The decades the institution existed, the main jazz style recorded
What institution it was (venue, studio, or residence.) 
The address the institution existed at
The exact dates it existed
The popular musicians that played at that institution
What the map calls the entry
The url in the map
What the institution did for the jazz community
Who inputted it
Note left by who inputted it
How confident I am of each classification of type of jazz
How supportive the map is of each classification
The styles confirmed in the source
all dates on the map
If the institution had multiple jazz styles throughout the years
note on the phases of each institution

Which fields came directly from the map

name
map_entry_title
decades
type
address
dates
all_dates_on_map
associated_musicians
styles_named_in_source
classification_source

Which fields you created or interpreted

id
jazz_style
style_relationship
classification_confidence
classification_note
label_check
multiple_phases
phase_note

How the 51 records were selected

Random selection

How missing values are represented

I honestly never thought about representing missing values. I just go with thinking about how difficult gathering information of sources is.

How style categories were assigned
How to install the required packages and run the analysis