#!/usr/bin/env python3
"""Generate countries catalog (~100) with population + founding year."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from asset_utils import enrich_photos, slugify, sync_photo_ok, write_dataset  # noqa: E402

OUT_DIR = ROOT / "frontend" / "public" / "assets" / "countries"
PHOTOS_DIR = OUT_DIR / "photos"
META_PATH = OUT_DIR / "countries.json"
README_PATH = OUT_DIR / "README.md"
ASSET_PREFIX = "/assets/countries/photos"

# name_pt, wikipediaTitle, population (approx mid-2020s), foundingYear, region
# foundingYear = independence / modern contemporary state (see README)
COUNTRIES: list[tuple[str, str, int, int, str]] = [
    ("China", "China", 1_410_000_000, 1949, "Ásia"),
    ("Índia", "India", 1_430_000_000, 1947, "Ásia"),
    ("Estados Unidos", "United_States", 340_000_000, 1776, "América do Norte"),
    ("Indonésia", "Indonesia", 280_000_000, 1945, "Ásia"),
    ("Paquistão", "Pakistan", 240_000_000, 1947, "Ásia"),
    ("Nigéria", "Nigeria", 230_000_000, 1960, "África"),
    ("Brasil", "Brazil", 215_000_000, 1822, "América do Sul"),
    ("Bangladesh", "Bangladesh", 173_000_000, 1971, "Ásia"),
    ("Rússia", "Russia", 144_000_000, 1991, "Europa/Ásia"),
    ("México", "Mexico", 130_000_000, 1821, "América do Norte"),
    ("Japão", "Japan", 123_000_000, 1868, "Ásia"),
    ("Etiópia", "Ethiopia", 130_000_000, 1941, "África"),
    ("Filipinas", "Philippines", 117_000_000, 1946, "Ásia"),
    ("Egito", "Egypt", 112_000_000, 1922, "África"),
    ("Vietnã", "Vietnam", 100_000_000, 1945, "Ásia"),
    ("República Democrática do Congo", "Democratic_Republic_of_the_Congo", 105_000_000, 1960, "África"),
    ("Turquia", "Turkey", 86_000_000, 1923, "Europa/Ásia"),
    ("Irã", "Iran", 89_000_000, 1979, "Ásia"),
    ("Alemanha", "Germany", 84_000_000, 1990, "Europa"),
    ("Tailândia", "Thailand", 72_000_000, 1932, "Ásia"),
    ("Reino Unido", "United_Kingdom", 68_000_000, 1707, "Europa"),
    ("França", "France", 68_000_000, 1792, "Europa"),
    ("Itália", "Italy", 59_000_000, 1861, "Europa"),
    ("África do Sul", "South_Africa", 62_000_000, 1961, "África"),
    ("Tanzânia", "Tanzania", 67_000_000, 1961, "África"),
    ("Mianmar", "Myanmar", 54_000_000, 1948, "Ásia"),
    ("Coreia do Sul", "South_Korea", 52_000_000, 1948, "Ásia"),
    ("Colômbia", "Colombia", 52_000_000, 1810, "América do Sul"),
    ("Quênia", "Kenya", 55_000_000, 1963, "África"),
    ("Espanha", "Spain", 48_000_000, 1479, "Europa"),
    ("Argentina", "Argentina", 46_000_000, 1816, "América do Sul"),
    ("Argélia", "Algeria", 46_000_000, 1962, "África"),
    ("Sudão", "Sudan", 48_000_000, 1956, "África"),
    ("Uganda", "Uganda", 48_000_000, 1962, "África"),
    ("Iraque", "Iraq", 45_000_000, 1932, "Ásia"),
    ("Ucrânia", "Ukraine", 37_000_000, 1991, "Europa"),
    ("Polônia", "Poland", 38_000_000, 1918, "Europa"),
    ("Canadá", "Canada", 40_000_000, 1867, "América do Norte"),
    ("Marrocos", "Morocco", 38_000_000, 1956, "África"),
    ("Arábia Saudita", "Saudi_Arabia", 36_000_000, 1932, "Ásia"),
    ("Uzbequistão", "Uzbekistan", 36_000_000, 1991, "Ásia"),
    ("Peru", "Peru", 34_000_000, 1821, "América do Sul"),
    ("Malásia", "Malaysia", 34_000_000, 1957, "Ásia"),
    ("Angola", "Angola", 36_000_000, 1975, "África"),
    ("Moçambique", "Mozambique", 33_000_000, 1975, "África"),
    ("Gana", "Ghana", 34_000_000, 1957, "África"),
    ("Iêmen", "Yemen", 34_000_000, 1990, "Ásia"),
    ("Nepal", "Nepal", 31_000_000, 1768, "Ásia"),
    ("Venezuela", "Venezuela", 28_000_000, 1811, "América do Sul"),
    ("Madagascar", "Madagascar", 30_000_000, 1960, "África"),
    ("Camarões", "Cameroon", 28_000_000, 1960, "África"),
    ("Costa do Marfim", "Ivory_Coast", 29_000_000, 1960, "África"),
    ("Coreia do Norte", "North_Korea", 26_000_000, 1948, "Ásia"),
    ("Austrália", "Australia", 27_000_000, 1901, "Oceania"),
    ("Níger", "Niger", 27_000_000, 1960, "África"),
    ("Taiwan", "Taiwan", 23_000_000, 1949, "Ásia"),
    ("Sri Lanka", "Sri_Lanka", 22_000_000, 1948, "Ásia"),
    ("Burkina Faso", "Burkina_Faso", 23_000_000, 1960, "África"),
    ("Mali", "Mali", 23_000_000, 1960, "África"),
    ("Romênia", "Romania", 19_000_000, 1877, "Europa"),
    ("Malaui", "Malawi", 21_000_000, 1964, "África"),
    ("Chile", "Chile", 19_000_000, 1818, "América do Sul"),
    ("Cazaquistão", "Kazakhstan", 20_000_000, 1991, "Ásia"),
    ("Zâmbia", "Zambia", 20_000_000, 1964, "África"),
    ("Guatemala", "Guatemala", 18_000_000, 1821, "América Central"),
    ("Equador", "Ecuador", 18_000_000, 1822, "América do Sul"),
    ("Síria", "Syria", 23_000_000, 1946, "Ásia"),
    ("Países Baixos", "Netherlands", 18_000_000, 1581, "Europa"),
    ("Senegal", "Senegal", 18_000_000, 1960, "África"),
    ("Camboja", "Cambodia", 17_000_000, 1953, "Ásia"),
    ("Chade", "Chad", 18_000_000, 1960, "África"),
    ("Somália", "Somalia", 18_000_000, 1960, "África"),
    ("Zimbábue", "Zimbabwe", 16_000_000, 1980, "África"),
    ("Guiné", "Guinea", 14_000_000, 1958, "África"),
    ("Ruanda", "Rwanda", 14_000_000, 1962, "África"),
    ("Benin", "Benin", 14_000_000, 1960, "África"),
    ("Burundi", "Burundi", 13_000_000, 1962, "África"),
    ("Tunísia", "Tunisia", 12_000_000, 1956, "África"),
    ("Bolívia", "Bolivia", 12_000_000, 1825, "América do Sul"),
    ("Bélgica", "Belgium", 11_700_000, 1830, "Europa"),
    ("Haiti", "Haiti", 11_700_000, 1804, "América Central"),
    ("Cuba", "Cuba", 11_000_000, 1902, "América Central"),
    ("República Dominicana", "Dominican_Republic", 11_300_000, 1844, "América Central"),
    ("República Tcheca", "Czech_Republic", 10_800_000, 1993, "Europa"),
    ("Grécia", "Greece", 10_400_000, 1830, "Europa"),
    ("Jordânia", "Jordan", 11_300_000, 1946, "Ásia"),
    ("Azerbaijão", "Azerbaijan", 10_300_000, 1991, "Ásia"),
    ("Portugal", "Portugal", 10_400_000, 1143, "Europa"),
    ("Suécia", "Sweden", 10_500_000, 1523, "Europa"),
    ("Hungria", "Hungary", 9_600_000, 1918, "Europa"),
    ("Emirados Árabes Unidos", "United_Arab_Emirates", 9_500_000, 1971, "Ásia"),
    ("Belarus", "Belarus", 9_200_000, 1991, "Europa"),
    ("Israel", "Israel", 9_800_000, 1948, "Ásia"),
    ("Honduras", "Honduras", 10_600_000, 1821, "América Central"),
    ("Áustria", "Austria", 9_100_000, 1955, "Europa"),
    ("Suíça", "Switzerland", 8_900_000, 1291, "Europa"),
    ("Tajiquistão", "Tajikistan", 10_100_000, 1991, "Ásia"),
    ("Papua-Nova Guiné", "Papua_New_Guinea", 10_300_000, 1975, "Oceania"),
    ("Sérvia", "Serbia", 6_600_000, 2006, "Europa"),
    ("Paraguai", "Paraguay", 6_800_000, 1811, "América do Sul"),
    ("Bulgária", "Bulgaria", 6_400_000, 1908, "Europa"),
    ("Líbano", "Lebanon", 5_500_000, 1943, "Ásia"),
    ("Nicarágua", "Nicaragua", 7_000_000, 1821, "América Central"),
    ("El Salvador", "El_Salvador", 6_300_000, 1821, "América Central"),
    ("Dinamarca", "Denmark", 5_900_000, 1849, "Europa"),
    ("Singapura", "Singapore", 5_900_000, 1965, "Ásia"),
    ("Finlândia", "Finland", 5_600_000, 1917, "Europa"),
    ("Eslováquia", "Slovakia", 5_400_000, 1993, "Europa"),
    ("Noruega", "Norway", 5_500_000, 1905, "Europa"),
    ("Costa Rica", "Costa_Rica", 5_200_000, 1821, "América Central"),
    ("Irlanda", "Republic_of_Ireland", 5_300_000, 1922, "Europa"),
    ("Nova Zelândia", "New_Zealand", 5_200_000, 1907, "Oceania"),
    ("Croácia", "Croatia", 3_900_000, 1991, "Europa"),
    ("Uruguai", "Uruguay", 3_400_000, 1825, "América do Sul"),
    ("Panamá", "Panama", 4_400_000, 1903, "América Central"),
    ("Geórgia", "Georgia_(country)", 3_700_000, 1991, "Ásia"),
    ("Mongólia", "Mongolia", 3_400_000, 1911, "Ásia"),
    ("Armênia", "Armenia", 2_800_000, 1991, "Ásia"),
    ("Lituânia", "Lithuania", 2_800_000, 1990, "Europa"),
    ("Qatar", "Qatar", 2_900_000, 1971, "Ásia"),
    ("Jamaica", "Jamaica", 2_800_000, 1962, "América Central"),
    ("Albânia", "Albania", 2_800_000, 1912, "Europa"),
    ("Namíbia", "Namibia", 2_600_000, 1990, "África"),
    ("Botsuana", "Botswana", 2_400_000, 1966, "África"),
    ("Eslovênia", "Slovenia", 2_100_000, 1991, "Europa"),
    ("Letônia", "Latvia", 1_800_000, 1991, "Europa"),
    ("Bahrein", "Bahrain", 1_500_000, 1971, "Ásia"),
    ("Estônia", "Estonia", 1_300_000, 1991, "Europa"),
    ("Trinidad e Tobago", "Trinidad_and_Tobago", 1_500_000, 1962, "América Central"),
    ("Chipre", "Cyprus", 1_300_000, 1960, "Europa"),
    ("Maurício", "Mauritius", 1_300_000, 1968, "África"),
    ("Luxemburgo", "Luxembourg", 660_000, 1839, "Europa"),
    ("Malta", "Malta", 540_000, 1964, "Europa"),
    ("Islândia", "Iceland", 390_000, 1944, "Europa"),
    ("Belize", "Belize", 410_000, 1981, "América Central"),
    ("Barbados", "Barbados", 280_000, 1966, "América Central"),
    ("Monaco", "Monaco", 39_000, 1297, "Europa"),
    ("Vaticano", "Vatican_City", 800, 1929, "Europa"),
]


def build_items() -> list[dict]:
    items: list[dict] = []
    seen: set[str] = set()
    for name, wiki, population, founding, region in COUNTRIES:
        item_id = slugify(name)
        if item_id in seen:
            item_id = slugify(f"{name}-{founding}")
        seen.add(item_id)
        items.append(
            {
                "id": item_id,
                "name": name,
                "wikipediaTitle": wiki,
                "population": population,
                "foundingYear": founding,
                "region": region,
                "photo": f"{ASSET_PREFIX}/{item_id}.jpg",
                "photoSource": None,
                "photoOk": False,
            }
        )
    return items


def write_readme() -> None:
    README_PATH.write_text(
        """# Country assets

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
""",
        encoding="utf-8",
    )


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    items = build_items()
    print(f"Building {len(items)} countries")
    enriched = enrich_photos(
        items,
        photos_dir=PHOTOS_DIR,
        asset_prefix=ASSET_PREFIX,
        label_key="name",
        placeholder_colors={
            "top": "#0b3d4a",
            "bottom": "#061820",
            "accent": "#3d9aad",
            "text": "#e6f4f6",
        },
    )
    ok = sum(1 for c in enriched if c["photoOk"])
    write_dataset(
        META_PATH,
        {
            "version": 1,
            "count": len(enriched),
            "fields": {
                "population": "Approximate mid-2020s population (absolute)",
                "foundingYear": "Independence / modern contemporary state year",
                "photoOk": "True when a usable JPG exists",
            },
            "countries": enriched,
        },
    )
    write_readme()
    print(f"Wrote {len(enriched)} countries; photoOk={ok}")


if __name__ == "__main__":
    if "--sync-photos" in sys.argv:
        ok, bad = sync_photo_ok(META_PATH, PHOTOS_DIR, ASSET_PREFIX, "countries")
        print(f"Synced photoOk: true={ok} false={bad}")
    else:
        main()
