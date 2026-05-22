import argparse
import json
import os
import re
import sys
from datetime import date
from pathlib import Path

from dotenv import load_dotenv

from genius_client import find_artist_id, get_artist_songs
from lyrics_scraper import fetch_lyrics
from lyrics_parser import parse_lyrics

load_dotenv()

def slug(name: str) -> str:
    name = re.sub(r'[^\w\s-]', '', name)
    return name.lower().strip().replace(" ", "-")

def load_existing(path: Path) -> dict | None:
    if not path.exists():
        return None
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except json.JSONDecodeError:
        print(f"[ERR] {path} is corrupted. Delete it and retry.")
        sys.exit(1)

def save(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def main():
    parser = argparse.ArgumentParser(description="Scrape Genius lyrics for an artist")
    parser.add_argument("--artist", required=True, help="Artist name (e.g. 'Booba')")
    parser.add_argument("--max-songs", type=int, default=int(os.getenv("DEFAULT_MAX_SONGS", 100)))
    args = parser.parse_args()

    token = os.getenv("GENIUS_TOKEN")
    if not token:
        print("[ERR] GENIUS_TOKEN not set. Copy .env.example to .env and add your token.")
        sys.exit(1)

    sleep = float(os.getenv("SLEEP_BETWEEN_REQUESTS", 1.5))
    output_path = Path("data") / f"{slug(args.artist)}.json"

    existing = load_existing(output_path)
    existing_titles = set()
    if existing:
        existing_titles = {s["title"] for s in existing["songs"]}
        result = existing
    else:
        result = {
            "artist": args.artist,
            "scraped_at": str(date.today()),
            "songs": [],
        }

    print(f"Searching for artist: {args.artist}")
    artist_id = find_artist_id(args.artist, token)
    if not artist_id:
        print(f"[ERR] Artist '{args.artist}' not found on Genius.")
        sys.exit(1)

    songs = get_artist_songs(artist_id, args.artist, token, max_songs=args.max_songs)
    print(f"Found {len(songs)} songs. Starting scrape...")

    for song in songs:
        title = song["title"]
        if title in existing_titles:
            print(f"[SKIP] {title} — déjà présent")
            continue
        try:
            raw = fetch_lyrics(song["url"], sleep=sleep)
            lines = parse_lyrics(raw)
            result["songs"].append({
                "title": title,
                "album": song["album"],
                "lines": lines,
            })
            existing_titles.add(title)
            save(output_path, result)
            print(f"[OK] {title} — {len(lines)} lignes")
        except Exception as e:
            print(f"[ERR] {title} — {e}")

    print(f"\nDone. {len(result['songs'])} songs saved to {output_path}")

if __name__ == "__main__":
    main()
