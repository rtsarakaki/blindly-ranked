# Atrizes

`actresses.json` — metade feminina do mesmo ranking de atores e atrizes. Não existe categoria separada: `/atores` carrega os dois pools. `/atrizes` redireciona para essa página.

## Fields

| Field | Meaning |
| --- | --- |
| `name` | Display name |
| `birthYear` | Year of birth from the Wikipedia lead |
| `origin` | `Brasil` for the Brazilian pool; omitted for Hollywood |
| `heightCm` | Height in centimeters when the infobox lists it |
| `firstFilmYear` | Approximate year of first credited film |
| `photo` | Local path under `/assets/actresses/photos/` |
| `photoOk` | `true` when a real JPG exists (not an SVG placeholder) |

## Honesty

Birth years come from Wikipedia leads. Heights and debut years are curated for gameplay and may be approximate. Photos prefer Wikimedia.

## Regenerate

```bash
python3 scripts/generate_actresses_dataset.py
python3 scripts/generate_actresses_dataset.py --sync-photos
python3 scripts/enrich_catalog_photos.py --only=actresses
python3 scripts/fill_missing_media.py --only=actresses
python3 scripts/enrich_hollywood_metrics.py
```
