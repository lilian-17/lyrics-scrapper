# Lyrics Scraper Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a CLI Python pipeline that scrapes lyrics from Genius for a given artist, cleans them line by line, and saves them as a structured JSON file to feed a Discord quote bot.

**Architecture:** Three independent modules (`genius_client`, `lyrics_scraper`, `lyrics_parser`) wired together by a CLI entry point (`scraper.py`). Each module has one responsibility and can be tested in isolation. The HTML scraping logic is isolated in a single function so that Genius markup changes require only a one-line fix.

**Tech Stack:** Python 3.10+, `requests`, `beautifulsoup4`, `python-dotenv`, `pytest`

---

## File Map

| File | Responsibility |
|------|---------------|
| `requirements.txt` | Declare dependencies |
| `.gitignore` | Ignore `.env`, `data/`, `__pycache__` |
| `.env.example` | Config template (committed) |
| `lyrics_parser.py` | Clean raw text, split into lines |
| `genius_client.py` | Genius API: find artist ID, list song URLs |
| `lyrics_scraper.py` | HTTP fetch + BeautifulSoup extraction |
| `scraper.py` | CLI entry point, orchestration, JSON I/O |
| `tests/test_lyrics_parser.py` | Unit tests for parser |
| `tests/test_genius_client.py` | Unit tests for API client (mocked) |
| `tests/test_lyrics_scraper.py` | Unit tests for scraper (mocked HTML) |

---

## Task 1: Project Setup

**Files:**
- Create: `requirements.txt`
- Create: `.gitignore`
- Create: `.env.example`
- Create: `tests/__init__.py`

- [ ] **Step 1: Create `requirements.txt`**

```
requests==2.31.0
beautifulsoup4==4.12.3
python-dotenv==1.0.1
pytest==8.1.1
```

- [ ] **Step 2: Create `.gitignore`**

```
.env
data/
__pycache__/
*.pyc
.pytest_cache/
```

- [ ] **Step 3: Create `.env.example`**

```
GENIUS_TOKEN=your_token_here
DEFAULT_MAX_SONGS=100
SLEEP_BETWEEN_REQUESTS=1.5
```

- [ ] **Step 4: Create `tests/__init__.py`** (fichier vide)

- [ ] **Step 5: Install dependencies**

```bash
pip install -r requirements.txt
```

Expected: packages installed without error.

- [ ] **Step 6: Commit**

```bash
git add requirements.txt .gitignore .env.example tests/__init__.py
git commit -m "chore: project setup with dependencies and config template"
```

---

## Task 2: `lyrics_parser.py`

**Files:**
- Create: `lyrics_parser.py`
- Create: `tests/test_lyrics_parser.py`

- [ ] **Step 1: Write the failing tests**

```python
# tests/test_lyrics_parser.py
from lyrics_parser import parse_lyrics

def test_removes_section_tags():
    raw = "[Couplet 1]\nJe suis le mal\n[Hook]\nQuand la nuit"
    result = parse_lyrics(raw)
    assert result == ["Je suis le mal", "Quand la nuit"]

def test_filters_empty_lines():
    raw = "Ligne une\n\n\nLigne deux"
    result = parse_lyrics(raw)
    assert result == ["Ligne une", "Ligne deux"]

def test_filters_lines_shorter_than_3_words():
    raw = "Yo\nJe suis là\nOK"
    result = parse_lyrics(raw)
    assert result == ["Je suis là"]

def test_strips_whitespace():
    raw = "  Je suis le mal  \n  Quand la nuit s'éveille  "
    result = parse_lyrics(raw)
    assert result == ["Je suis le mal", "Quand la nuit s'éveille"]

def test_empty_input_returns_empty_list():
    assert parse_lyrics("") == []

def test_only_tags_returns_empty_list():
    raw = "[Couplet 1]\n[Hook]\n[Bridge]"
    assert parse_lyrics(raw) == []
```

- [ ] **Step 2: Run tests to verify they fail**

```bash
pytest tests/test_lyrics_parser.py -v
```

Expected: `ModuleNotFoundError: No module named 'lyrics_parser'`

- [ ] **Step 3: Implement `lyrics_parser.py`**

```python
import re

def parse_lyrics(raw_text: str) -> list[str]:
    lines = raw_text.splitlines()
    result = []
    for line in lines:
        line = re.sub(r'\[.*?\]', '', line).strip()
        if len(line.split()) >= 3:
            result.append(line)
    return result
```

- [ ] **Step 4: Run tests to verify they pass**

```bash
pytest tests/test_lyrics_parser.py -v
```

Expected: 6 tests PASSED.

- [ ] **Step 5: Commit**

```bash
git add lyrics_parser.py tests/test_lyrics_parser.py
git commit -m "feat: add lyrics parser with line cleaning and filtering"
```

---

## Task 3: `lyrics_scraper.py`

**Files:**
- Create: `lyrics_scraper.py`
- Create: `tests/test_lyrics_scraper.py`

- [ ] **Step 1: Write the failing tests**

```python
# tests/test_lyrics_scraper.py
from lyrics_scraper import extract_lyrics

SAMPLE_HTML = """
<html><body>
  <div data-lyrics-container="true">
    Première ligne<br/>
    Deuxième ligne
  </div>
  <div data-lyrics-container="true">
    Troisième ligne
  </div>
</body></html>
"""

EMPTY_HTML = "<html><body><p>No lyrics here</p></body></html>"

def test_extracts_text_from_lyrics_containers():
    result = extract_lyrics(SAMPLE_HTML)
    assert "Première ligne" in result
    assert "Deuxième ligne" in result
    assert "Troisième ligne" in result

def test_returns_empty_string_when_no_container():
    result = extract_lyrics(EMPTY_HTML)
    assert result == ""

def test_joins_multiple_containers_with_newline():
    result = extract_lyrics(SAMPLE_HTML)
    lines = [l for l in result.splitlines() if l.strip()]
    assert len(lines) >= 3
```

- [ ] **Step 2: Run tests to verify they fail**

```bash
pytest tests/test_lyrics_scraper.py -v
```

Expected: `ModuleNotFoundError: No module named 'lyrics_scraper'`

- [ ] **Step 3: Implement `lyrics_scraper.py`**

```python
import time
import requests
from bs4 import BeautifulSoup

def extract_lyrics(html: str) -> str:
    soup = BeautifulSoup(html, "html.parser")
    containers = soup.find_all("div", attrs={"data-lyrics-container": True})
    if not containers:
        return ""
    parts = []
    for container in containers:
        for br in container.find_all("br"):
            br.replace_with("\n")
        parts.append(container.get_text())
    return "\n".join(parts)

def fetch_lyrics(url: str, sleep: float = 1.5) -> str:
    headers = {"User-Agent": "Mozilla/5.0"}
    time.sleep(sleep)
    response = requests.get(url, headers=headers, timeout=10)
    response.raise_for_status()
    return extract_lyrics(response.text)
```

- [ ] **Step 4: Run tests to verify they pass**

```bash
pytest tests/test_lyrics_scraper.py -v
```

Expected: 3 tests PASSED.

- [ ] **Step 5: Commit**

```bash
git add lyrics_scraper.py tests/test_lyrics_scraper.py
git commit -m "feat: add lyrics scraper with BeautifulSoup HTML extraction"
```

---

## Task 4: `genius_client.py`

**Files:**
- Create: `genius_client.py`
- Create: `tests/test_genius_client.py`

- [ ] **Step 1: Write the failing tests**

```python
# tests/test_genius_client.py
from unittest.mock import patch, MagicMock
from genius_client import find_artist_id, get_artist_songs

SEARCH_RESPONSE = {
    "response": {
        "hits": [
            {
                "result": {
                    "primary_artist": {
                        "id": 2522,
                        "name": "Booba"
                    }
                }
            }
        ]
    }
}

SONGS_PAGE_1 = {
    "response": {
        "songs": [
            {"title": "Pitbull", "url": "https://genius.com/Booba-pitbull", "album": {"name": "Lunatic"}, "primary_artist": {"name": "Booba"}},
            {"title": "Feat Track", "url": "https://genius.com/other-feat", "album": None, "primary_artist": {"name": "Other"}},
        ],
        "next_page": None
    }
}

def test_find_artist_id_returns_id():
    with patch("genius_client.requests.get") as mock_get:
        mock_get.return_value.json.return_value = SEARCH_RESPONSE
        mock_get.return_value.raise_for_status = MagicMock()
        result = find_artist_id("Booba", token="fake_token")
        assert result == 2522

def test_find_artist_id_returns_none_when_not_found():
    with patch("genius_client.requests.get") as mock_get:
        mock_get.return_value.json.return_value = {"response": {"hits": []}}
        mock_get.return_value.raise_for_status = MagicMock()
        result = find_artist_id("Unknown Artist", token="fake_token")
        assert result is None

def test_get_artist_songs_filters_featuring():
    with patch("genius_client.requests.get") as mock_get:
        mock_get.return_value.json.return_value = SONGS_PAGE_1
        mock_get.return_value.raise_for_status = MagicMock()
        songs = get_artist_songs(artist_id=2522, artist_name="Booba", token="fake_token", max_songs=10)
        assert len(songs) == 1
        assert songs[0]["title"] == "Pitbull"
        assert songs[0]["url"] == "https://genius.com/Booba-pitbull"
        assert songs[0]["album"] == "Lunatic"

def test_get_artist_songs_handles_null_album():
    songs_with_null_album = {
        "response": {
            "songs": [
                {"title": "Track", "url": "https://genius.com/track", "album": None, "primary_artist": {"name": "Booba"}},
            ],
            "next_page": None
        }
    }
    with patch("genius_client.requests.get") as mock_get:
        mock_get.return_value.json.return_value = songs_with_null_album
        mock_get.return_value.raise_for_status = MagicMock()
        songs = get_artist_songs(artist_id=2522, artist_name="Booba", token="fake_token", max_songs=10)
        assert songs[0]["album"] == "Unknown"
```

- [ ] **Step 2: Run tests to verify they fail**

```bash
pytest tests/test_genius_client.py -v
```

Expected: `ModuleNotFoundError: No module named 'genius_client'`

- [ ] **Step 3: Implement `genius_client.py`**

```python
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
    if hits:
        return hits[0]["result"]["primary_artist"]["id"]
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
        for song in data["songs"]:
            if song["primary_artist"]["name"].lower() != artist_name.lower():
                continue
            songs.append({
                "title": song["title"],
                "url": song["url"],
                "album": song["album"]["name"] if song["album"] else "Unknown",
            })
            if len(songs) >= max_songs:
                break
        if not data["next_page"]:
            break
        page = data["next_page"]
    return songs
```

- [ ] **Step 4: Run tests to verify they pass**

```bash
pytest tests/test_genius_client.py -v
```

Expected: 4 tests PASSED.

- [ ] **Step 5: Commit**

```bash
git add genius_client.py tests/test_genius_client.py
git commit -m "feat: add Genius API client with artist search and song listing"
```

---

## Task 5: `scraper.py` — CLI & orchestration

**Files:**
- Create: `scraper.py`
- Create: `data/.gitkeep`

- [ ] **Step 1: Create `data/.gitkeep`** (fichier vide pour que git track le dossier)

- [ ] **Step 2: Implement `scraper.py`**

```python
import argparse
import json
import os
import sys
from datetime import date
from pathlib import Path

from dotenv import load_dotenv

from genius_client import find_artist_id, get_artist_songs
from lyrics_scraper import fetch_lyrics
from lyrics_parser import parse_lyrics

load_dotenv()

def slug(name: str) -> str:
    return name.lower().replace(" ", "-")

def load_existing(path: Path) -> dict:
    if path.exists():
        with open(path) as f:
            return json.load(f)
    return None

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
```

- [ ] **Step 3: Run a smoke test (dry run without real token)**

```bash
python scraper.py --artist "Booba"
```

Expected output:
```
[ERR] GENIUS_TOKEN not set. Copy .env.example to .env and add your token.
```

- [ ] **Step 4: Run the full test suite**

```bash
pytest -v
```

Expected: all tests PASSED (11 total).

- [ ] **Step 5: Commit**

```bash
git add scraper.py data/.gitkeep
git commit -m "feat: add CLI entry point with orchestration and resume support"
```

---

## Task 6: README

**Files:**
- Create: `README.md`

- [ ] **Step 1: Create `README.md`**

```markdown
# lyrics-scrapper

Scrape les paroles d'un artiste depuis Genius et les sauvegarde en JSON structuré, phrase par phrase.

## Installation

```bash
pip install -r requirements.txt
cp .env.example .env
# Ajouter ton token Genius dans .env
```

Obtenir un token Genius : https://genius.com/api-clients (créer une app, copier "Client Access Token")

## Usage

```bash
python scraper.py --artist "Booba"
python scraper.py --artist "SCH" --max-songs 30
```

Le fichier est sauvegardé dans `data/<artiste>.json` après chaque chanson.
Si tu relances la commande, les chansons déjà présentes sont skippées automatiquement.

## Format de sortie

```json
{
  "artist": "Booba",
  "scraped_at": "2026-05-22",
  "songs": [
    {
      "title": "Pitbull",
      "album": "Lunatic",
      "lines": ["Je suis le mal qui sommeille", "Quand la nuit s'éveille"]
    }
  ]
}
```

## Tests

```bash
pytest -v
```
```

- [ ] **Step 2: Commit**

```bash
git add README.md
git commit -m "docs: add README with installation and usage instructions"
```

---

## Self-Review

**Spec coverage:**
- ✅ `genius_client.py` — API search + pagination + featuring filter
- ✅ `lyrics_scraper.py` — BeautifulSoup, `extract_lyrics` isolée, délai configurable
- ✅ `lyrics_parser.py` — suppression tags, split lignes, filtre < 3 mots
- ✅ Format JSON : `artist`, `scraped_at`, `songs[].title/album/lines`
- ✅ Robustesse : skip sur erreur, reprise si JSON existant, logs `[OK]/[SKIP]/[ERR]`
- ✅ Config `.env` : `GENIUS_TOKEN`, `DEFAULT_MAX_SONGS`, `SLEEP_BETWEEN_REQUESTS`
- ✅ `.env.example` committé
- ✅ `data/` dans `.gitignore`

**Placeholder scan:** Aucun TBD, aucun TODO, tous les steps ont du code complet.

**Type consistency:** `fetch_lyrics(url, sleep)` → `parse_lyrics(raw)` → consistent dans `scraper.py`. `get_artist_songs` retourne `list[dict]` avec clés `title/url/album` consommées identiquement dans `scraper.py`.
