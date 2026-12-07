# Football club assets

`clubs.json` — famous football clubs pool for Blindly Ranked.

## Fields

| Field | Meaning |
| --- | --- |
| `name` | Display name |
| `foundedYear` | Club foundation year |
| `majorTitles` | Approximate total of **major trophies** (see scope) |
| `lastTitleYear` | Year of the most recent major trophy (approx.) |
| `country` | Ambient country label (not a ranking metric) |
| `photo` | Crest/photo under `/assets/clubs/photos/` |
| `photoOk` | `true` when a real JPG exists |

## Escopo de títulos (`majorTitles`)

Soma aproximada de títulos **oficiais maiores**: ligas nacionais de primeira divisão, principais copas domésticas, competições continentais (Libertadores/Champions e equivalentes) e Mundiais de Clubes / Intercontinentais.  
Não inclui amistosos, torneios estaduais menores (exceto quando historicamente contados como título principal do clube em fontes populares) — o número é **gameplay-friendly**, não uma auditoria FIFA/CBF.

## Honesty

Contagens e anos são **aproximados** e podem divergir entre fontes; use para ranquear às cegas, não como estatística oficial.

## Regenerate

```bash
python3 scripts/generate_clubs_dataset.py
python3 scripts/generate_clubs_dataset.py --sync-photos
python3 scripts/enrich_catalog_photos.py --only=clubs
python3 scripts/fill_missing_media.py --only=clubs
```
