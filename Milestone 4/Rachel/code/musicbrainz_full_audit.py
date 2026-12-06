import requests
import time
import pandas as pd
from pathlib import Path

data_path = Path(__file__).resolve().parent.parent / "data"
df = pd.read_csv( data_path / "music_collaborations_dataset.csv")

df["Entity Type"]= df["Song URL"].str.split("/").str[3]

print(df["Entity Type"].value_counts())

def get_musicbrainz_data(api_url,params):
    headers = {"User-Agent": "is310-course-scraper/1.0 (student project)"}
    
    try:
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
        return response

    except requests.exceptions.RequestException as error:
        print("Error occurred:", error)
        return None
    
    finally:
        time.sleep(3)

def get_entity_params(entity_type):
    if entity_type == "release":
        return {"fmt": "json", "inc": "labels+artist-credits+recordings"}
    elif entity_type == "recording":
        return {"fmt": "json", "inc": "artist-credits+releases"}
    elif entity_type == "release-group":
        return {"fmt": "json", "inc": "artist-credits+releases"}
    else:
        return {"fmt": "json"}

def audit_song(song):
    song_title = song["Song Title"]
    song_url = song["Song URL"]
    entity_type = song["Entity Type"]

    result= {
        "ID": song["ID"],
        "Song Title": song_title,
        "Pop Artist": song["Pop Artist"],
        "Collaborating Artist": song["Collaborating Artist"],
        "Entity Type": entity_type,
        "Song URL": song_url,
    }

    api_url = song_url.replace("musicbrainz.org/", "musicbrainz.org/ws/2/")
    params = get_entity_params(entity_type)

    response = get_musicbrainz_data(api_url, params)

    if response is None:
        result["API Status"] = "Request Failed"
        return result

    result["API Status"] = response.status_code

    if response.status_code == 200:
        data = response.json()
        result["Title"] = data.get("title")

        if entity_type == "release":
            result["Release ID"] = data.get("id")
            result["Release Date"] = data.get("date")
            result["Country"] = data.get("country")
            result["Release Status"] = data.get("status")

            labels = []

            for label in data.get("label-info", []):
                label_data = label.get("label") or {}
                label_name = label_data.get("name")

                if label_name:
                    labels.append(label_name)

            result["Record Labels"] = "; ".join(labels)
            
            match_tracks= []

            for medium in data.get("media", []):
                for track in medium.get("tracks", []):
                    if track.get("title", "").lower() == song_title.lower():
                        match_tracks.append(track)
            if len(match_tracks) == 1:
                track = match_tracks[0]
                result["Recording ID"] = track["recording"]["id"]

                result["Artist Credits"] = "; ".join(
                    artist.get("name") for artist in track.get("artist-credit", [])
                )

                result["Track Match"] = "Title Matched"

            else:
                result["Track Match"] = "Needs Review"

        elif entity_type == "recording":
            result["Recording ID"] = data.get("id")
            
            result["Artist Credits"] = "; ".join(
                artist.get("name") for artist in data.get("artist-credit", [])
            )
            releases= data.get("releases", [])
            result["Recording Releases Returned"] = len(releases)

        elif entity_type == "release-group":
            result["Release Group ID"] = data.get("id")
            result["First Release Date"] = data.get("first-release-date")
            result["Primary Type"] = data.get("primary-type")
            
            result["Artist Credits"] = "; ".join(
                artist.get("name") for artist in data.get("artist-credit", [])
            )
            releases= data.get("releases", [])
            result["Release Group Releases Returned"] = len(releases)

    credits = result.get("Artist Credits", "")
    if credits:
        credited_artists = credits.lower().split("; ")

        pop_matches = song["Pop Artist"].lower() in credited_artists
        collab_matches = song["Collaborating Artist"].lower() in credited_artists

        if pop_matches and collab_matches:
            result["Artist Match"] = "Both Matched"
        else:
            result["Artist Match"] = "Needs Review"
    else:
        result["Artist Match"] = "No Artist Credits Found"

    api_date= result.get("Release Date") or result.get("First Release Date")

    if api_date:
        api_year = api_date[:4]
        dataset_year = str(song["Release Year"])

        result["API Release Year"] = api_year

        if api_year == dataset_year:
            result["Release Year Match"] = "Matched"
        else:
            result["Release Year Match"] = "Needs Review"
    else:
        result["Release Year Match"] = "Not Available"

    api_labels = result.get("Record Labels", "")
    dataset_labels = song["Song/ Release Label"]

    if api_labels and pd.notna(dataset_labels):
        if api_labels.lower().strip() == str(dataset_labels).lower().strip():
            result["Label Match"]= "Matched"
        else:
            result["Label Match"] = "Needs Review"
    else:
        result["Label Match"]= "Not Available"

    return result

results= []

for index, song in df.iterrows():
    print("Audting", song["Song Title"])

    result= audit_song(song)
    results.append(result)

audit_df= pd.DataFrame(results)

print(audit_df)
print("Total Songs Audited", len(audit_df))

audit_df.to_csv(data_path / "musicbrainz_full_audit.csv", index=False)

print("\nAPI Status:")
print(audit_df["API Status"].value_counts(dropna=False))

print("\nArtist Match:")
print(audit_df["Artist Match"].value_counts(dropna=False))

print("\nRelease Year Match:")
print(audit_df["Release Year Match"].value_counts(dropna=False))

print("\nLabel Match:")
print(audit_df["Label Match"].value_counts(dropna=False))