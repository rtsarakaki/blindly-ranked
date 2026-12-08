# Atores

`actors.json` — metade masculina do ranking único de atores e atrizes. O jogo junta este arquivo com `actresses.json`.

## Fields

| Field | Meaning |
| --- | --- |
| `name` | Display name |
| `birthYear` | Year of birth from the Wikipedia lead |
| `origin` | `Brasil` for the Brazilian pool; omitted for Hollywood |
| `heightCm` | Height in centimeters when the infobox lists it |
| `firstFilmYear` | Approximate year of first credited film |
| `photo` | Local path under `/assets/actors/photos/` |
| `photoOk` | `true` when a real JPG exists (not an SVG placeholder) |

## Honesty

Birth years come from Wikipedia leads. Heights and debut years are curated for gameplay and may be approximate. Photos prefer Wikimedia.

## Regenerate

```bash
python3 scripts/generate_actors_dataset.py
python3 scripts/generate_actors_dataset.py --sync-photos
python3 scripts/enrich_catalog_photos.py --only=actors
python3 scripts/fill_missing_media.py --only=actors
python3 scripts/enrich_hollywood_metrics.py
```
