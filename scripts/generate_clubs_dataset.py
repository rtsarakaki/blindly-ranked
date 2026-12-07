#!/usr/bin/env python3
"""Generate football clubs catalog (~100) with founded year, titles, last title."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from asset_utils import enrich_photos, slugify, sync_photo_ok, write_dataset  # noqa: E402

OUT_DIR = ROOT / "frontend" / "public" / "assets" / "clubs"
PHOTOS_DIR = OUT_DIR / "photos"
META_PATH = OUT_DIR / "clubs.json"
README_PATH = OUT_DIR / "README.md"
ASSET_PREFIX = "/assets/clubs/photos"

# name, wikipediaTitle, foundedYear, majorTitles, lastTitleYear, country
# majorTitles ≈ league + domestic cups + continental + Club World Cup (approx totals)
CLUBS: list[tuple[str, str, int, int, int, str]] = [
    # Brazil
    ("Flamengo", "Clube_de_Regatas_do_Flamengo", 1895, 50, 2020, "Brasil"),
    ("Palmeiras", "Sociedade_Esportiva_Palmeiras", 1914, 52, 2023, "Brasil"),
    ("Santos", "Santos_FC", 1912, 34, 2011, "Brasil"),
    ("São Paulo", "São_Paulo_FC", 1930, 32, 2023, "Brasil"),
    ("Corinthians", "Sport_Club_Corinthians_Paulista", 1910, 38, 2019, "Brasil"),
    ("Grêmio", "Grêmio_Foot-Ball_Porto_Alegrense", 1903, 42, 2023, "Brasil"),
    ("Internacional", "Sport_Club_Internacional", 1909, 40, 2011, "Brasil"),
    ("Cruzeiro", "Cruzeiro_Esporte_Clube", 1921, 38, 2018, "Brasil"),
    ("Atlético Mineiro", "Clube_Atlético_Mineiro", 1908, 30, 2021, "Brasil"),
    ("Vasco da Gama", "CR_Vasco_da_Gama", 1898, 28, 2016, "Brasil"),
    ("Fluminense", "Fluminense_FC", 1902, 28, 2023, "Brasil"),
    ("Botafogo", "Botafogo_de_Futebol_e_Regatas", 1904, 24, 2024, "Brasil"),
    ("Athletico Paranaense", "Club_Athletico_Paranaense", 1924, 14, 2021, "Brasil"),
    ("Bahia", "Esporte_Clube_Bahia", 1931, 12, 2025, "Brasil"),
    ("Sport Recife", "Sport_Club_do_Recife", 1905, 14, 2014, "Brasil"),
    ("Coritiba", "Coritiba_Foot_Ball_Club", 1909, 12, 2011, "Brasil"),
    ("Guarani", "Guarani_FC", 1911, 6, 1978, "Brasil"),
    ("Chapecoense", "Associação_Chapecoense_de_Futebol", 1973, 4, 2020, "Brasil"),
    ("Fortaleza", "Fortaleza_Esporte_Clube", 1918, 10, 2024, "Brasil"),
    ("Ceará", "Ceará_Sporting_Club", 1914, 8, 2020, "Brasil"),
    ("Goiás", "Goiás_Esporte_Clube", 1943, 10, 2012, "Brasil"),
    ("Atlético Goianiense", "Atlético_Clube_Goianiense", 1937, 6, 2016, "Brasil"),
    ("Red Bull Bragantino", "Red_Bull_Bragantino", 1928, 4, 2021, "Brasil"),
    ("Cuiabá", "Cuiabá_Esporte_Clube", 2001, 3, 2021, "Brasil"),
    # Europe — Spain
    ("Real Madrid", "Real_Madrid_CF", 1902, 105, 2024, "Espanha"),
    ("Barcelona", "FC_Barcelona", 1899, 100, 2025, "Espanha"),
    ("Atlético de Madrid", "Atlético_Madrid", 1903, 36, 2021, "Espanha"),
    ("Sevilla", "Sevilla_FC", 1890, 24, 2023, "Espanha"),
    ("Valencia", "Valencia_CF", 1919, 22, 2019, "Espanha"),
    ("Athletic Bilbao", "Athletic_Bilbao", 1898, 35, 2024, "Espanha"),
    ("Real Sociedad", "Real_Sociedad", 1909, 10, 2020, "Espanha"),
    ("Villarreal", "Villarreal_CF", 1923, 4, 2021, "Espanha"),
    # Europe — England
    ("Manchester United", "Manchester_United_F.C.", 1878, 68, 2024, "Inglaterra"),
    ("Liverpool", "Liverpool_F.C.", 1892, 70, 2024, "Inglaterra"),
    ("Arsenal", "Arsenal_F.C.", 1886, 48, 2020, "Inglaterra"),
    ("Chelsea", "Chelsea_F.C.", 1905, 36, 2025, "Inglaterra"),
    ("Manchester City", "Manchester_City_F.C.", 1880, 36, 2024, "Inglaterra"),
    ("Tottenham Hotspur", "Tottenham_Hotspur_F.C.", 1882, 26, 2008, "Inglaterra"),
    ("Aston Villa", "Aston_Villa_F.C.", 1874, 25, 1996, "Inglaterra"),
    ("Everton", "Everton_F.C.", 1878, 24, 1995, "Inglaterra"),
    ("Newcastle United", "Newcastle_United_F.C.", 1892, 14, 1969, "Inglaterra"),
    ("Leeds United", "Leeds_United_F.C.", 1919, 12, 1992, "Inglaterra"),
    ("West Ham United", "West_Ham_United_F.C.", 1895, 8, 2023, "Inglaterra"),
    ("Leicester City", "Leicester_City_F.C.", 1884, 6, 2021, "Inglaterra"),
    # Europe — Italy
    ("Juventus", "Juventus_FC", 1897, 70, 2024, "Itália"),
    ("AC Milan", "AC_Milan", 1899, 52, 2022, "Itália"),
    ("Inter de Milão", "Inter_Milan", 1908, 46, 2024, "Itália"),
    ("Napoli", "SSC_Napoli", 1926, 14, 2023, "Itália"),
    ("Roma", "A.S._Roma", 1927, 16, 2022, "Itália"),
    ("Lazio", "S.S._Lazio", 1900, 16, 2019, "Itália"),
    ("Fiorentina", "ACF_Fiorentina", 1926, 12, 2001, "Itália"),
    ("Torino", "Torino_FC", 1906, 14, 1993, "Itália"),
    # Europe — Germany
    ("Bayern de Munique", "FC_Bayern_Munich", 1900, 85, 2025, "Alemanha"),
    ("Borussia Dortmund", "Borussia_Dortmund", 1909, 24, 2021, "Alemanha"),
    ("Hamburger SV", "Hamburger_SV", 1887, 12, 1987, "Alemanha"),
    ("Schalke 04", "FC_Schalke_04", 1904, 14, 2011, "Alemanha"),
    ("Werder Bremen", "SV_Werder_Bremen", 1899, 12, 2009, "Alemanha"),
    ("RB Leipzig", "RB_Leipzig", 2009, 4, 2023, "Alemanha"),
    ("Bayer Leverkusen", "Bayer_04_Leverkusen", 1904, 4, 2024, "Alemanha"),
    # Europe — France
    ("Paris Saint-Germain", "Paris_Saint-Germain_FC", 1970, 48, 2025, "França"),
    ("Olympique de Marseille", "Olympique_de_Marseille", 1899, 28, 2012, "França"),
    ("Olympique Lyonnais", "Olympique_Lyonnais", 1950, 26, 2012, "França"),
    ("AS Monaco", "AS_Monaco_FC", 1924, 16, 2017, "França"),
    ("Saint-Étienne", "AS_Saint-Étienne", 1919, 18, 1981, "França"),
    ("Lille", "Lille_OSC", 1944, 8, 2021, "França"),
    # Europe — Portugal
    ("Benfica", "S.L._Benfica", 1904, 86, 2025, "Portugal"),
    ("Porto", "FC_Porto", 1893, 84, 2023, "Portugal"),
    ("Sporting CP", "Sporting_CP", 1906, 54, 2024, "Portugal"),
    # Europe — Netherlands
    ("Ajax", "AFC_Ajax", 1900, 74, 2022, "Países Baixos"),
    ("PSV Eindhoven", "PSV_Eindhoven", 1913, 50, 2025, "Países Baixos"),
    ("Feyenoord", "Feyenoord", 1908, 36, 2023, "Países Baixos"),
    # Europe — rest
    ("Celtic", "Celtic_F.C.", 1887, 120, 2025, "Escócia"),
    ("Rangers", "Rangers_F.C.", 1872, 120, 2024, "Escócia"),
    ("Anderlecht", "R.S.C._Anderlecht", 1908, 48, 2017, "Bélgica"),
    ("Club Brugge", "Club_Brugge_KV", 1891, 30, 2024, "Bélgica"),
    ("Galatasaray", "Galatasaray_S.K._(football)", 1905, 50, 2024, "Turquia"),
    ("Fenerbahçe", "Fenerbahçe_S.K._(football)", 1907, 40, 2023, "Turquia"),
    ("Olympiacos", "Olympiacos_F.C.", 1925, 70, 2024, "Grécia"),
    ("Red Star Belgrade", "Red_Star_Belgrade", 1945, 55, 2024, "Sérvia"),
    ("Dinamo Zagreb", "GNK_Dinamo_Zagreb", 1911, 40, 2024, "Croácia"),
    ("Shakhtar Donetsk", "FC_Shakhtar_Donetsk", 1936, 40, 2024, "Ucrânia"),
    ("Zenit", "FC_Zenit_Saint_Petersburg", 1925, 30, 2024, "Rússia"),
    ("CSKA Moscou", "PFC_CSKA_Moscow", 1911, 28, 2016, "Rússia"),
    # Americas / world
    ("Boca Juniors", "Club_Atlético_Boca_Juniors", 1905, 74, 2022, "Argentina"),
    ("River Plate", "Club_Atlético_River_Plate", 1901, 70, 2023, "Argentina"),
    ("Independiente", "Club_Atlético_Independiente", 1905, 45, 2017, "Argentina"),
    ("Racing Club", "Racing_Club_de_Avellaneda", 1903, 35, 2019, "Argentina"),
    ("Peñarol", "Club_Atlético_Peñarol", 1891, 55, 2021, "Uruguai"),
    ("Nacional", "Club_Nacional_de_Football", 1899, 55, 2022, "Uruguai"),
    ("Colo-Colo", "Colo-Colo", 1925, 45, 2022, "Chile"),
    ("Universidad de Chile", "Club_Universidad_de_Chile", 1927, 30, 2017, "Chile"),
    ("América", "Club_América", 1916, 40, 2024, "México"),
    ("Guadalajara", "C.D._Guadalajara", 1906, 28, 2018, "México"),
    ("Al Ahly", "Al_Ahly_SC", 1907, 140, 2024, "Egito"),
    ("Zamalek", "Zamalek_SC", 1911, 50, 2021, "Egito"),
    ("Kaizer Chiefs", "Kaizer_Chiefs_F.C.", 1970, 50, 2015, "África do Sul"),
    ("Al Hilal", "Al_Hilal_SFC", 1957, 70, 2024, "Arábia Saudita"),
    ("Al Nassr", "Al_Nassr_FC", 1955, 30, 2023, "Arábia Saudita"),
    ("Urawa Red Diamonds", "Urawa_Red_Diamonds", 1950, 20, 2022, "Japão"),
    ("Kashima Antlers", "Kashima_Antlers", 1947, 28, 2016, "Japão"),
    ("Jeonbuk Hyundai", "Jeonbuk_Hyundai_Motors_FC", 1994, 20, 2021, "Coreia do Sul"),
    ("Guangzhou", "Guangzhou_F.C.", 1954, 16, 2017, "China"),
    ("LA Galaxy", "LA_Galaxy", 1994, 12, 2014, "EUA"),
    ("Inter Miami", "Inter_Miami_CF", 2018, 2, 2024, "EUA"),
    ("Seattle Sounders", "Seattle_Sounders_FC", 2007, 6, 2022, "EUA"),
    ("Toronto FC", "Toronto_FC", 2005, 4, 2017, "Canadá"),
]


def build_items() -> list[dict]:
    items: list[dict] = []
    seen: set[str] = set()
    for name, wiki, founded, titles, last_title, country in CLUBS:
        item_id = slugify(name)
        if item_id in seen:
            item_id = slugify(f"{name}-{founded}")
        seen.add(item_id)
        items.append(
            {
                "id": item_id,
                "name": name,
                "wikipediaTitle": wiki,
                "foundedYear": founded,
                "majorTitles": titles,
                "lastTitleYear": last_title,
                "country": country,
                "photo": f"{ASSET_PREFIX}/{item_id}.jpg",
                "photoSource": None,
                "photoOk": False,
            }
        )
    return items


def write_readme() -> None:
    README_PATH.write_text(
        """# Football club assets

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
""",
        encoding="utf-8",
    )


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    items = build_items()
    print(f"Building {len(items)} clubs")
    enriched = enrich_photos(
        items,
        photos_dir=PHOTOS_DIR,
        asset_prefix=ASSET_PREFIX,
        label_key="name",
        placeholder_colors={
            "top": "#1a2740",
            "bottom": "#0a101c",
            "accent": "#c9a227",
            "text": "#f2ead8",
        },
    )
    ok = sum(1 for c in enriched if c["photoOk"])
    write_dataset(
        META_PATH,
        {
            "version": 1,
            "count": len(enriched),
            "fields": {
                "foundedYear": "Club foundation year",
                "majorTitles": "Approx. major trophies total (league+cups+continental+CWC)",
                "lastTitleYear": "Year of most recent major trophy",
                "photoOk": "True when a usable JPG exists",
            },
            "clubs": enriched,
        },
    )
    write_readme()
    print(f"Wrote {len(enriched)} clubs; photoOk={ok}")


if __name__ == "__main__":
    if "--sync-photos" in sys.argv:
        ok, bad = sync_photo_ok(META_PATH, PHOTOS_DIR, ASSET_PREFIX, "clubs")
        print(f"Synced photoOk: true={ok} false={bad}")
    else:
        main()
