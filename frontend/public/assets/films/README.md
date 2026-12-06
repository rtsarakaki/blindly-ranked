# Film assets

`films.json` — famous films pool for Blindly Ranked.

## Fields

| Field | Meaning |
| --- | --- |
| `title` / `name` | Display title |
| `boxOffice` | Approximate worldwide box office in USD |
| `releaseYear` | Year of theatrical release |
| `photo` | Local poster/thumb under `/assets/films/photos/` |
| `photoOk` | `true` when a real JPG exists |

## Honesty

Box-office figures are approximate (rounded, often cited worldwide totals) for gameplay — not audited financial data.

## Regenerate

```bash
python3 scripts/generate_films_dataset.py
python3 scripts/generate_films_dataset.py --sync-photos
python3 scripts/enrich_catalog_photos.py --only=films
python3 scripts/fill_missing_media.py --only=films
```
