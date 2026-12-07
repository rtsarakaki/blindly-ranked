# Hollywood — atores

`actors.json` — pool de **atores de Hollywood** para Blindly Ranked.

## Fields

| Field | Meaning |
| --- | --- |
| `name` | Display name |
| `birthYear` | Approximate year of birth (gameplay; may be approximate) |
| `heightCm` | Height in centimeters (sorting); display as meters |
| `firstFilmYear` | Approximate year of first credited film |
| `photo` | Local path under `/assets/actors/photos/` |
| `photoOk` | `true` when a real JPG exists (not an SVG placeholder) |

## Honesty

Birth years, heights, debut years, and photos are curated for gameplay. Prefer official / Wikimedia sources; stats may be approximate.

## Regenerate

```bash
python3 scripts/generate_actors_dataset.py
python3 scripts/generate_actors_dataset.py --sync-photos
# Retry missing Wikipedia thumbs (sequential, polite):
python3 scripts/enrich_catalog_photos.py --only=actors
# Multi-source fill (Wikipedia en/pt, Commons, iTunes):
python3 scripts/fill_missing_media.py --only=actors
# Height + first film year:
python3 scripts/enrich_hollywood_metrics.py
```
