# Band assets

`bands.json` — famous bands pool for Blindly Ranked.

## Fields

| Field | Meaning |
| --- | --- |
| `name` | Display name |
| `formedYear` | Year the band formed |
| `longevityYears` | Integer years active (formation → breakup, or → 2026 if still active) |
| `activeEndYear` | Breakup year, or `null` if still active |
| `origin` | Ambient country label (not a ranking metric) |
| `photo` | Optional cover/photo under `/assets/bands/photos/` |
| `photoOk` | `true` when a real JPG exists |

## Tempo de duração

`longevityYears = endYear - formedYear` (mínimo 1). Se a banda ainda está ativa, `endYear = 2026`.

## Honesty

Anos e longevidade são **aproximados** (hiatos, reformações e line-ups podem variar). Fotos costumam vir de Wikipedia/Commons.

## Regenerate

```bash
python3 scripts/generate_bands_dataset.py
python3 scripts/generate_bands_dataset.py --sync-photos
python3 scripts/enrich_catalog_photos.py --only=bands
python3 scripts/fill_missing_media.py --only=bands
```
