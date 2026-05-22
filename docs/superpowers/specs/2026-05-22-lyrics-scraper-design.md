# Lyrics Scraper — Design Spec

**Date:** 2026-05-22
**Objectif:** Pipeline CLI pour scraper les paroles de rap FR depuis Genius, les structurer phrase par phrase en JSON, afin d'alimenter un bot Discord qui cite des phrases aléatoires.

---

## Contexte

Le scraper est la première étape d'un système plus large. Le JSON produit sera consommé par un bot Discord pour la fonctionnalité `!quote <artiste>`. L'outil doit être stable sur le long terme et facile à maintenir si Genius change son HTML.

---

## Architecture

Pipeline CLI en Python avec 3 modules indépendants :

```
[genius_client.py]  →  [lyrics_scraper.py]  →  [lyrics_parser.py]
  API Genius             Scraping HTML           Nettoyage & JSON
  artiste + URLs         texte brut              phrases propres
```

**Point d'entrée :**
```bash
python scraper.py --artist "Booba" --max-songs 50
```

---

## Modules

### `genius_client.py`
- Authentification via token Genius (`GENIUS_TOKEN` en variable d'environnement)
- Recherche d'un artiste par nom via l'endpoint `/search`
- Récupération de toutes les chansons via `/artists/{id}/songs` avec pagination
- Filtre optionnel : exclure les morceaux où l'artiste n'est pas l'artiste principal (featuring)
- Retourne une liste de `{"title": str, "album": str, "url": str}`

### `lyrics_scraper.py`
- Utilise `requests` + `BeautifulSoup`
- Cible les `<div data-lyrics-container>` du HTML Genius
- Fonction centrale `extract_lyrics(html) -> str` isolée pour faciliter la maintenance si le markup Genius change
- Délai configurable entre les requêtes (`SLEEP_BETWEEN_REQUESTS`, défaut 1.5s) pour éviter le rate-limiting

### `lyrics_parser.py`
- Supprime les annotations entre crochets : `[Couplet 1]`, `[Hook]`, `[Bridge]`, etc.
- Découpe le texte ligne par ligne (un retour à la ligne = une phrase)
- Filtre les lignes vides et les lignes de moins de 3 mots
- Retourne une liste de strings propres

---

## Format JSON de sortie

Fichier produit : `data/<artiste_slug>.json`

```json
{
  "artist": "Booba",
  "scraped_at": "2026-05-22",
  "songs": [
    {
      "title": "Pitbull",
      "album": "Lunatic",
      "lines": [
        "Je suis le mal qui sommeille",
        "Quand la nuit s'éveille"
      ]
    }
  ]
}
```

---

## Robustesse

- **Erreurs par chanson isolées** : si une chanson échoue (403, timeout, HTML inattendu), elle est skippée avec un warning — le run continue
- **Reprise** : si le fichier JSON de l'artiste existe déjà, les chansons déjà présentes sont skippées (pas de re-scraping inutile)
- **Logs console clairs** :
  - `[OK] Pitbull — 42 lignes`
  - `[SKIP] Pitbull — déjà présent`
  - `[ERR] Encore — timeout`

---

## Configuration

Fichier `.env` (non commité) :
```
GENIUS_TOKEN=xxxxx
DEFAULT_MAX_SONGS=100
SLEEP_BETWEEN_REQUESTS=1.5
```

Fichier `.env.example` commité comme template.

---

## Structure du projet

```
lyrics-scrapper/
├── scraper.py              # point d'entrée CLI
├── genius_client.py        # API Genius
├── lyrics_scraper.py       # scraping HTML
├── lyrics_parser.py        # nettoyage & découpage
├── data/                   # JSON générés (gitignore)
│   └── booba.json
├── .env                    # secrets (gitignore)
├── .env.example            # template
├── requirements.txt
└── README.md
```

---

## Dépendances Python

```
requests
beautifulsoup4
python-dotenv
```

---

## Hors scope

- Interface web ou GUI
- Base de données (SQLite, PostgreSQL)
- Le bot Discord lui-même
- Support multi-langues (focus Rap FR / Genius)
