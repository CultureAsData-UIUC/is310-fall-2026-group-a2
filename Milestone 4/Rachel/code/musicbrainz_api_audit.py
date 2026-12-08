import requests
import time
import pandas as pd
from pathlib import Path

data_path = Path(__file__).resolve().parent.parent / "data"
df = pd.read_csv( data_path / "music_collaborations_dataset.csv")

df["Entity Type"]= df["Song URL"].str.split("/").str[3]
print(df["Entity Type"].value_counts(dropna= False))

results= [] 

test_df= df.groupby("Entity Type").head(1)
for index, first_song in test_df.iterrows():
    song_title = first_song["Song Title"]
    song_url = first_song["Song URL"]
    
    entity_type= song_url.split("/")[3]
    print("Song:", song_title)
    print("Entity Type:", entity_type)

    result= {
        "ID": first_song["ID"],
        "Song Title": song_title,
        "Song URL": song_url,
        "Entity Type": entity_type
    }

    api_url = song_url.replace("musicbrainz.org/", "musicbrainz.org/ws/2/")

    headers = {"User-Agent": "is310-course-scraper/1.0 (student project; rtam7@illinois.edu)"}

    if entity_type== "release":
        params= {"fmt": "json", "inc": "labels+artist-credits+recordings"}
    elif entity_type== "recording":
        params= {"fmt": "json", "inc": "artist-credits+releases"}
    elif entity_type== "release-group":
        params= {"fmt": "json", "inc": "artist-credits+releases"}
    else:
        params= {"fmt": "json"}
        
    response = requests.get(
        api_url,
        headers=headers,
        params=params,
        timeout=15
    )

    if response.status_code == 503:
        print("Server Busy. Retrying in 10 seconds...")
        time.sleep(10)

        response = requests.get(
            api_url,
            headers=headers,
            params=params,
            timeout=15
        )

    result["API Status"]= response.status_code

    if response.status_code == 200:
        data = response.json()
        print("Title: ", data.get("title"))

        result["API Title"]= data.get("title")
        
        
        # Release Section
        if entity_type== "release":
            result["Release ID"]= data.get("id")
            result["Release Date"]= data.get("date")
            result["Country"]= data.get("country")
            result["Release Status"]= data.get("status")
            print("Release Date: ", data.get("date"))
            print("Country: ", data.get("country"))
            print("Status: ", data.get("status"))

            labels= []
            for label in data.get("label-info", []):
                label_data= label.get("label") or {}
                label_name= label_data.get("name")
                if label_name:
                    labels.append(label_name)
                    print("Record Label: ", label_name)
            result["Record Labels"]= "; ".join(labels)

            match_tracks= []

            for medium in data.get("media", []):
                for track in medium.get("tracks", []):
                    if track.get("title", "").lower() == song_title.lower():
                        match_tracks.append(track)

            if len(match_tracks) == 1:
                track= match_tracks[0]
                result["Recording ID"]= track["recording"]["id"]
                result["Artist Credits"]= "; ".join(
                    artist["name"] for artist in track.get("artist-credit", []))
                result["Track Match"]= "Title Matched"
            else:
                result["Track Match"]= "Needs Review"

        # Recording Section
        elif entity_type== "recording":
            result["Recording ID"]= data.get("id")
            result["Artist Credits"]= "; ".join(
                artist["name"] for artist in data.get("artist-credit", []))
            result["Recording Release Returned"]= len(data.get("releases", []))

            print("Recording ID: ", data.get("id"))

            for artist in data.get("artist-credit", []):
                print("Artist: ", artist["name"])

            releases = data.get("releases", [])
            print("Release Returned: ", len(releases))

            for release in releases:
                print("Release Title: ", release.get("title"))
                print("Release Date: ", release.get("date"))
                print("Country: ", release.get("country"))
                print("Release ID: ", release.get("id"))
                print()

        # Release Group Section
        elif entity_type== "release-group":
            result["Release Group ID"]= data.get("id")
            result["First Release Date"]= data.get("first-release-date")
            result["Primary Type"]= data.get("primary-type")
            result["Group Releases Returned"]= len(data.get("releases", []))
            result["Artist Credits"]= "; ".join(
                artist["name"] for artist in data.get("artist-credit", []))
            print("Release Group ID: ", data.get("id"))
            print("First Release Date: ", data.get("first-release-date"))
            print("Primary Type: ", data.get("primary-type"))

            releases = data.get("releases", [])
            print("Release Returned: ", len(releases))

            for release in releases:
                print("Release Title: ", release.get("title"))
                print("Release Date: ", release.get("date"))
                print("Release ID: ", release.get("id"))
                print()
    else:
        print("Error:", response.status_code)
        print(response.text)

    results.append(result)
    time.sleep(3)

audit_df = pd.DataFrame(results)
print(audit_df.to_string(index=False))
print("Total Songs Audited:", len(audit_df))
audit_df.to_csv(data_path / "musicbrainz_coverage.csv", index=False) 

