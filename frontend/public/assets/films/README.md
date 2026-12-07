# Film assets

`films.json` — famous films pool for Blindly Ranked.

## Fields

| Field | Meaning |
| --- | --- |
| `title` / `name` | Display title in **Brazilian Portuguese** (common theatrical name) |
| `originalTitle` | English original title (reference; ids stay based on this) |
| `boxOffice` | Approximate worldwide box office in USD |
| `releaseYear` | Year of theatrical release |
| `photo` | Local poster/thumb under `/assets/films/photos/` |
| `photoOk` | `true` when a real JPG exists |

## Titles

Display names use the usual BR release title (e.g. *O Poderoso Chefão*, *Interestelar*).  
Stable photo ids keep the English slug (`the-godfather-1972.jpg`). Mapping lives in `scripts/film_pt_titles.py`.

## Honesty

Box-office figures are approximate (rounded, often cited worldwide totals) for gameplay — not audited financial data. PT titles are the common Brazilian market names, not a legal localization audit.

## Regenerate

```bash
python3 scripts/generate_films_dataset.py
python3 scripts/generate_films_dataset.py --sync-photos
python3 scripts/apply_film_pt_titles.py
```
