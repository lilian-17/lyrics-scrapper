import requests

BASE_URL = "https://api.genius.com"

def _headers(token: str) -> dict:
    return {"Authorization": f"Bearer {token}"}

def find_artist_id(artist_name: str, token: str) -> int | None:
    resp = requests.get(
        f"{BASE_URL}/search",
        headers=_headers(token),
        params={"q": artist_name},
        timeout=10,
    )
    resp.raise_for_status()
    hits = resp.json()["response"]["hits"]
    for hit in hits:
        artist = hit["result"]["primary_artist"]
        if artist["name"].lower() == artist_name.lower():
            return artist["id"]
    return None

def get_artist_songs(artist_id: int, artist_name: str, token: str, max_songs: int = 100) -> list[dict]:
    songs = []
    page = 1
    while len(songs) < max_songs:
        resp = requests.get(
            f"{BASE_URL}/artists/{artist_id}/songs",
            headers=_headers(token),
            params={"per_page": 50, "page": page, "sort": "popularity"},
            timeout=10,
        )
        resp.raise_for_status()
        data = resp.json()["response"]
        added_this_page = 0
        for song in data["songs"]:
            if song["primary_artist"]["name"].lower() != artist_name.lower():
                continue
            songs.append({
                "title": song["title"],
                "url": song["url"],
                "album": song.get("album", {}).get("name", "Unknown") if song.get("album") else "Unknown",
            })
            added_this_page += 1
            if len(songs) >= max_songs:
                break
        if not data["next_page"] or added_this_page == 0:
            break
        page = data["next_page"]
    return songs
