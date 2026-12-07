# Country assets

`countries.json` — famous countries pool for Blindly Ranked.

## Fields

| Field | Meaning |
| --- | --- |
| `name` | Display name (PT-BR) |
| `population` | Approximate mid-2020s population (absolute) |
| `foundingYear` | Independence / modern contemporary state year (see below) |
| `region` | Ambient geography label (not a ranking metric) |
| `photo` | Local image under `/assets/countries/photos/` |
| `photoOk` | `true` when a real JPG exists |

## Ano de fundação / criação

Usamos o **ano de independência** ou a **fundação do Estado moderno contemporâneo** mais citado em fontes gerais (ex.: Brasil 1822, Índia 1947, Alemanha reunificada 1990, Rússia pós-URSS 1991). Não é necessariamente a primeira entidade histórica do território.

## Honesty

População e anos são **aproximados** para jogabilidade — não substituem dados oficiais do censo ou tratados.

## Regenerate

```bash
python3 scripts/generate_countries_dataset.py
python3 scripts/generate_countries_dataset.py --sync-photos
python3 scripts/enrich_catalog_photos.py --only=countries
python3 scripts/fill_missing_media.py --only=countries
```
