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
