# Hollywood — atrizes

`actresses.json` — pool de **atrizes de Hollywood** para Blindly Ranked.

## Fields

| Field | Meaning |
| --- | --- |
| `name` | Display name |
| `birthYear` | Approximate year of birth (gameplay; may be approximate) |
| `heightCm` | Height in centimeters (sorting); display as meters |
| `firstFilmYear` | Approximate year of first credited film |
| `photo` | Local path under `/assets/actresses/photos/` |
| `photoOk` | `true` when a real JPG exists (not an SVG placeholder) |

## Honesty

Birth years, heights, debut years, and photos are curated for gameplay. Prefer Wikimedia thumbs; values may be approximate.

## Regenerate

```bash
python3 scripts/generate_actresses_dataset.py
python3 scripts/generate_actresses_dataset.py --sync-photos
python3 scripts/enrich_catalog_photos.py --only=actresses
python3 scripts/fill_missing_media.py --only=actresses
python3 scripts/enrich_hollywood_metrics.py
```
