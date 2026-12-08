#!/usr/bin/env python3
"""Generate bands catalog with formed year and longevity."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from asset_utils import enrich_photos, slugify, sync_photo_ok, write_dataset  # noqa: E402

OUT_DIR = ROOT / "frontend" / "public" / "assets" / "bands"
PHOTOS_DIR = OUT_DIR / "photos"
META_PATH = OUT_DIR / "bands.json"
README_PATH = OUT_DIR / "README.md"
ASSET_PREFIX = "/assets/bands/photos"
PRESENT_YEAR = 2026

# name, wikipediaTitle, formedYear, endYear or None, origin, optional pt.wikipedia title
BANDS: list[tuple] = [
    ("The Beatles", "The_Beatles", 1960, 1970, "Reino Unido"),
    ("The Rolling Stones", "The_Rolling_Stones", 1962, None, "Reino Unido"),
    ("Queen", "Queen_(band)", 1970, None, "Reino Unido"),
    ("Led Zeppelin", "Led_Zeppelin", 1968, 1980, "Reino Unido"),
    ("Pink Floyd", "Pink_Floyd", 1965, 2014, "Reino Unido"),
    ("The Who", "The_Who", 1964, None, "Reino Unido"),
    ("U2", "U2", 1976, None, "Irlanda"),
    ("Metallica", "Metallica", 1981, None, "EUA"),
    ("AC/DC", "AC/DC", 1973, None, "Austrália"),
    ("Nirvana", "Nirvana_(band)", 1987, 1994, "EUA"),
    ("Radiohead", "Radiohead", 1985, None, "Reino Unido"),
    ("Coldplay", "Coldplay", 1996, None, "Reino Unido"),
    ("Oasis", "Oasis_(band)", 1991, 2009, "Reino Unido"),
    ("Blur", "Blur_(band)", 1988, None, "Reino Unido"),
    ("Red Hot Chili Peppers", "Red_Hot_Chili_Peppers", 1983, None, "EUA"),
    ("Guns N' Roses", "Guns_N'_Roses", 1985, None, "EUA"),
    ("Aerosmith", "Aerosmith", 1970, None, "EUA"),
    ("Bon Jovi", "Bon_Jovi", 1983, None, "EUA"),
    ("Foo Fighters", "Foo_Fighters", 1994, None, "EUA"),
    ("Green Day", "Green_Day", 1987, None, "EUA"),
    ("Linkin Park", "Linkin_Park", 1996, None, "EUA"),
    ("Pearl Jam", "Pearl_Jam", 1990, None, "EUA"),
    ("Soundgarden", "Soundgarden", 1984, 2017, "EUA"),
    ("Alice in Chains", "Alice_in_Chains", 1987, None, "EUA"),
    ("Black Sabbath", "Black_Sabbath", 1968, 2017, "Reino Unido"),
    ("Iron Maiden", "Iron_Maiden", 1975, None, "Reino Unido"),
    ("Judas Priest", "Judas_Priest", 1969, None, "Reino Unido"),
    ("Deep Purple", "Deep_Purple", 1968, None, "Reino Unido"),
    ("The Doors", "The_Doors", 1965, 1973, "EUA"),
    ("The Beach Boys", "The_Beach_Boys", 1961, None, "EUA"),
    ("Eagles", "Eagles_(band)", 1971, None, "EUA"),
    ("Fleetwood Mac", "Fleetwood_Mac", 1967, None, "Reino Unido"),
    ("ABBA", "ABBA", 1972, 1982, "Suécia"),
    ("Bee Gees", "Bee_Gees", 1958, 2012, "Reino Unido"),
    ("The Police", "The_Police", 1977, 1986, "Reino Unido"),
    ("Duran Duran", "Duran_Duran", 1978, None, "Reino Unido"),
    ("Depeche Mode", "Depeche_Mode", 1980, None, "Reino Unido"),
    ("The Cure", "The_Cure", 1978, None, "Reino Unido"),
    ("R.E.M.", "R.E.M.", 1980, 2011, "EUA"),
    ("Talking Heads", "Talking_Heads", 1975, 1991, "EUA"),
    ("Joy Division", "Joy_Division", 1976, 1980, "Reino Unido"),
    ("New Order", "New_Order_(band)", 1980, None, "Reino Unido"),
    ("The Smiths", "The_Smiths", 1982, 1987, "Reino Unido"),
    ("Arctic Monkeys", "Arctic_Monkeys", 2002, None, "Reino Unido"),
    ("The Killers", "The_Killers", 2001, None, "EUA"),
    ("Muse", "Muse_(band)", 1994, None, "Reino Unido"),
    ("Imagine Dragons", "Imagine_Dragons", 2008, None, "EUA"),
    ("Maroon 5", "Maroon_5", 1994, None, "EUA"),
    ("OneRepublic", "OneRepublic", 2002, None, "EUA"),
    ("Twenty One Pilots", "Twenty_One_Pilots", 2009, None, "EUA"),
    ("Paramore", "Paramore", 2004, None, "EUA"),
    ("Fall Out Boy", "Fall_Out_Boy", 2001, None, "EUA"),
    ("My Chemical Romance", "My_Chemical_Romance", 2001, None, "EUA"),
    ("Panic! at the Disco", "Panic!_at_the_Disco", 2004, 2023, "EUA"),
    ("Blink-182", "Blink-182", 1992, None, "EUA"),
    ("The Offspring", "The_Offspring", 1984, None, "EUA"),
    ("Rage Against the Machine", "Rage_Against_the_Machine", 1991, None, "EUA"),
    ("System of a Down", "System_of_a_Down", 1994, None, "EUA"),
    ("Slipknot", "Slipknot", 1995, None, "EUA"),
    ("Korn", "Korn", 1993, None, "EUA"),
    ("Tool", "Tool_(band)", 1990, None, "EUA"),
    ("Nine Inch Nails", "Nine_Inch_Nails", 1988, None, "EUA"),
    ("Kiss", "Kiss_(band)", 1973, 2023, "EUA"),
    ("Van Halen", "Van_Halen", 1973, 2020, "EUA"),
    ("Def Leppard", "Def_Leppard", 1977, None, "Reino Unido"),
    ("Mötley Crüe", "Mötley_Crüe", 1981, None, "EUA"),
    ("Scorpions", "Scorpions_(band)", 1965, None, "Alemanha"),
    ("Rammstein", "Rammstein", 1994, None, "Alemanha"),
    ("Kraftwerk", "Kraftwerk", 1970, None, "Alemanha"),
    ("Daft Punk", "Daft_Punk", 1993, 2021, "França"),
    ("Gorillaz", "Gorillaz", 1998, None, "Reino Unido"),
    ("Massive Attack", "Massive_Attack", 1988, None, "Reino Unido"),
    ("Portishead", "Portishead_(band)", 1991, None, "Reino Unido"),
    ("The White Stripes", "The_White_Stripes", 1997, 2011, "EUA"),
    ("The Black Keys", "The_Black_Keys", 2001, None, "EUA"),
    ("Kings of Leon", "Kings_of_Leon", 1999, None, "EUA"),
    ("Florence and the Machine", "Florence_and_the_Machine", 2007, None, "Reino Unido"),
    ("Arcade Fire", "Arcade_Fire", 2001, None, "Canadá"),
    ("Tame Impala", "Tame_Impala", 2007, None, "Austrália"),
    ("BTS", "BTS", 2013, None, "Coreia do Sul"),
    ("Blackpink", "Blackpink", 2016, None, "Coreia do Sul"),
    ("EXO", "Exo_(group)", 2012, None, "Coreia do Sul"),
    ("TVXQ", "TVXQ", 2003, None, "Coreia do Sul"),
    ("Super Junior", "Super_Junior", 2005, None, "Coreia do Sul"),
    ("Legião Urbana", "Legião_Urbana", 1982, 1996, "Brasil", "Legião_Urbana"),
    ("Titãs", "Titãs_(banda)", 1982, None, "Brasil", "Titãs_(banda)"),
    ("Os Paralamas do Sucesso", "Os_Paralamas_do_Sucesso", 1982, None, "Brasil", "Os_Paralamas_do_Sucesso"),
    ("Barão Vermelho", "Barão_Vermelho", 1981, None, "Brasil", "Barão_Vermelho"),
    ("Capital Inicial", "Capital_Inicial", 1982, None, "Brasil", "Capital_Inicial"),
    ("Engenheiros do Hawaii", "Engenheiros_do_Hawaii", 1985, 2008, "Brasil", "Engenheiros_do_Hawaii"),
    ("RPM", "RPM_(banda)", 1984, None, "Brasil", "RPM_(banda)"),
    ("Sepultura", "Sepultura", 1984, 2026, "Brasil", "Sepultura_(banda)"),
    ("Charlie Brown Jr.", "Charlie_Brown_Jr.", 1992, 2013, "Brasil", "Charlie_Brown_Jr."),
    ("Skank", "Skank_(band)", 1991, 2023, "Brasil", "Skank"),
    ("Jota Quest", "Jota_Quest", 1993, None, "Brasil", "Jota_Quest"),
    ("NX Zero", "NX_Zero", 2001, None, "Brasil", "NX_Zero"),
    ("Fresno", "Fresno_(band)", 1999, None, "Brasil", "Fresno_(banda)"),
    ("Detonautas", "Detonautas", 1997, None, "Brasil", "Detonautas"),
    ("Los Hermanos", "Los_Hermanos", 1997, 2007, "Brasil", "Los_Hermanos"),
    ("Os Mutantes", "Os_Mutantes", 1966, None, "Brasil", "Os_Mutantes"),
    ("Novos Baianos", "Novos_Baianos", 1969, 1979, "Brasil", "Novos_Baianos"),
    ("Secos & Molhados", "Secos_&_Molhados", 1971, 1974, "Brasil", "Secos_&_Molhados"),
    ("A Cor do Som", "A_Cor_do_Som", 1977, None, "Brasil", "A_Cor_do_Som"),
    ("Boca Livre", "Boca_Livre", 1978, None, "Brasil", "Boca_Livre"),
    ("Fundo de Quintal", "Fundo_de_Quintal", 1978, None, "Brasil", "Fundo_de_Quintal"),
    ("Azymuth", "Azymuth", 1973, None, "Brasil", "Azymuth"),
    ("MPB4", "MPB4", 1965, None, "Brasil", "MPB4"),
    ("Roupa Nova", "Roupa_Nova", 1980, None, "Brasil", "Roupa_Nova"),
    ("Camisa de Vênus", "Camisa_de_Vênus", 1980, None, "Brasil", "Camisa_de_Vênus"),
    ("Ultraje a Rigor", "Ultraje_a_Rigor", 1980, None, "Brasil", "Ultraje_a_Rigor"),
    ("Kid Abelha", "Kid_Abelha", 1981, None, "Brasil", "Kid_Abelha"),
    ("Blitz", "Blitz_(banda)", 1981, None, "Brasil", "Blitz_(banda)"),
    ("Ira!", "Ira!", 1981, None, "Brasil", "Ira!"),
    ("Plebe Rude", "Plebe_Rude", 1981, None, "Brasil", "Plebe_Rude"),
    ("Ratos de Porão", "Ratos_de_Porão", 1981, None, "Brasil", "Ratos_de_Porão"),
    ("Exaltasamba", "Exaltasamba", 1982, None, "Brasil", "Exaltasamba"),
    ("Raça Negra", "Raça_Negra", 1983, None, "Brasil", "Raça_Negra"),
    ("Biquíni Cavadão", "Biquini_(banda)", 1985, None, "Brasil", "Biquini_(banda)"),
    ("Cidade Negra", "Cidade_Negra", 1986, None, "Brasil", "Cidade_Negra"),
    ("Raimundos", "Raimundos", 1987, None, "Brasil", "Raimundos"),
    ("Oficina G3", "Oficina_G3", 1987, None, "Brasil", "Oficina_G3"),
    ("Rosa de Saron", "Rosa_de_Saron", 1988, None, "Brasil", "Rosa_de_Saron"),
    ("Racionais MC's", "Racionais_MC's", 1988, None, "Brasil", "Racionais_MC's"),
    ("Só Pra Contrariar", "Só_Pra_Contrariar", 1989, None, "Brasil", "Só_Pra_Contrariar"),
    ("Sandy & Junior", "Sandy_&_Junior", 1990, 2007, "Brasil", "Sandy_&_Junior"),
    ("Angra", "Angra_(banda)", 1991, None, "Brasil", "Angra_(banda)"),
    ("Nação Zumbi", "Nação_Zumbi", 1991, None, "Brasil", "Nação_Zumbi"),
    ("Pato Fu", "Pato_Fu", 1992, None, "Brasil", "Pato_Fu"),
    ("Planet Hemp", "Planet_Hemp", 1993, 2025, "Brasil", "Planet_Hemp"),
    ("O Rappa", "O_Rappa", 1993, 2017, "Brasil", "O_Rappa"),
    ("Mamonas Assassinas", "Mamonas_Assassinas", 1995, 1996, "Brasil", "Mamonas_Assassinas"),
    ("CPM 22", "CPM_22", 1995, None, "Brasil", "CPM_22"),
    ("Natiruts", "Natiruts", 1996, 2024, "Brasil", "Natiruts"),
    ("Sorriso Maroto", "Sorriso_Maroto", 1997, None, "Brasil", "Sorriso_Maroto"),
    ("Tihuana", "Tihuana", 1999, None, "Brasil", "Tihuana"),
    ("KLB", "KLB", 2000, None, "Brasil", "KLB"),
    ("Forfun", "Forfun", 2001, None, "Brasil", "Forfun"),
    ("Vanguart", "Vanguart", 2002, None, "Brasil", "Vanguart"),
    ("Cansei de Ser Sexy", "Cansei_de_Ser_Sexy", 2003, None, "Brasil", "Cansei_de_Ser_Sexy"),
    ("Restart", "Restart", 2008, 2015, "Brasil", "Restart"),
    ("Scalene", "Scalene", 2009, None, "Brasil", "Scalene"),
    ("Boogarins", "Boogarins", 2012, None, "Brasil", "Boogarins"),
    ("Lagum", "Lagum", 2014, None, "Brasil", "Lagum"),
    ("Melim", "Melim", 2015, None, "Brasil", "Melim"),
    ("Jovem Dionisio", "Jovem_Dionisio", 2019, None, "Brasil", "Jovem_Dionisio"),
    ("Rouge", "Rouge", 2002, 2006, "Brasil", "Rouge"),
    ("Soda Stereo", "Soda_Stereo", 1982, 1997, "Argentina"),
    ("Maná", "Maná", 1986, None, "México"),
    ("Café Tacvba", "Café_Tacvba", 1989, None, "México"),
    ("The Clash", "The_Clash", 1976, 1986, "Reino Unido"),
    ("Sex Pistols", "Sex_Pistols", 1975, 1978, "Reino Unido"),
    ("Ramones", "Ramones", 1974, 1996, "EUA"),
    ("Blondie", "Blondie_(band)", 1974, None, "EUA"),
    ("No Doubt", "No_Doubt", 1986, None, "EUA"),
    ("Destiny's Child", "Destiny's_Child", 1990, 2006, "EUA"),
    ("Spice Girls", "Spice_Girls", 1994, 2000, "Reino Unido"),
    ("Backstreet Boys", "Backstreet_Boys", 1993, None, "EUA"),
    ("NSYNC", "NSYNC", 1995, 2002, "EUA"),
    ("One Direction", "One_Direction", 2010, 2016, "Reino Unido"),
    ("The 1975", "The_1975", 2002, None, "Reino Unido"),
    ("Wolf Alice", "Wolf_Alice", 2010, None, "Reino Unido"),
    ("The Strokes", "The_Strokes", 1998, None, "EUA"),
    ("The Kinks", "The_Kinks", 1963, None, "Reino Unido"),
    ("Creedence Clearwater Revival", "Creedence_Clearwater_Revival", 1967, 1972, "EUA"),
    ("Genesis", "Genesis_(band)", 1967, 2022, "Reino Unido"),
    ("Rush", "Rush_(band)", 1968, 2018, "Canadá"),
    ("Yes", "Yes_(band)", 1968, None, "Reino Unido"),
    ("Earth, Wind & Fire", "Earth,_Wind_&_Fire", 1969, None, "EUA"),
    ("Slayer", "Slayer", 1981, 2019, "EUA"),
    ("Megadeth", "Megadeth", 1983, None, "EUA"),
    ("Dream Theater", "Dream_Theater", 1985, None, "EUA"),
    ("Pixies", "Pixies_(band)", 1986, None, "EUA"),
    ("The Smashing Pumpkins", "The_Smashing_Pumpkins", 1988, None, "EUA"),
    ("The Cranberries", "The_Cranberries", 1989, 2019, "Irlanda"),
    ("TLC", "TLC_(group)", 1990, None, "EUA"),
    ("Weezer", "Weezer", 1992, None, "EUA"),
    ("Evanescence", "Evanescence", 1995, None, "EUA"),
    ("Nightwish", "Nightwish", 1996, None, "Finlândia"),
    ("Héroes del Silencio", "Héroes_del_Silencio", 1984, 1996, "Espanha"),
    ("Mecano", "Mecano", 1981, 1992, "Espanha"),
    ("La Oreja de Van Gogh", "La_Oreja_de_Van_Gogh", 1996, None, "Espanha"),
    ("Molotov", "Molotov_(band)", 1995, None, "México"),
    ("Los Fabulosos Cadillacs", "Los_Fabulosos_Cadillacs", 1985, None, "Argentina"),
    ("Rata Blanca", "Rata_Blanca", 1986, None, "Argentina"),
    ("Girls' Generation", "Girls'_Generation", 2007, None, "Coreia do Sul"),
    ("TWICE", "Twice_(group)", 2015, None, "Coreia do Sul"),
]


def longevity(formed: int, end: int | None) -> int:
    end_year = PRESENT_YEAR if end is None else end
    return max(1, end_year - formed)


def load_existing() -> dict[str, dict]:
    if not META_PATH.exists():
        return {}
    data = json.loads(META_PATH.read_text(encoding="utf-8"))
    return {
        item["id"]: item
        for item in data.get("bands", [])
        if isinstance(item, dict) and isinstance(item.get("id"), str)
    }


def build_items() -> list[dict]:
    existing = load_existing()
    items: list[dict] = []
    seen: set[str] = set()
    for row in BANDS:
        name, wiki, formed, end, origin = row[:5]
        pt_wiki = row[5] if len(row) > 5 else None
        item_id = slugify(name)
        if item_id in seen:
            item_id = slugify(f"{name}-{formed}")
        seen.add(item_id)
        prev = existing.get(item_id) or {}
        item: dict = {
            "id": item_id,
            "name": name,
            "wikipediaTitle": wiki,
            "formedYear": formed,
            "longevityYears": longevity(formed, end),
            "activeEndYear": end,
            "origin": origin,
            "photo": f"{ASSET_PREFIX}/{item_id}.jpg",
            "photoSource": prev.get("photoSource"),
            "photoOk": False,
        }
        if isinstance(pt_wiki, str) and pt_wiki:
            item["wikiFallbacks"] = [["pt", pt_wiki]]
        items.append(item)
    return items


def write_readme() -> None:
    README_PATH.write_text(
        f"""# Band assets

`bands.json` — famous bands pool for Blindly Ranked.

## Fields

| Field | Meaning |
| --- | --- |
| `name` | Display name |
| `formedYear` | Year the band formed |
| `longevityYears` | Integer years active (formation → breakup, or → {PRESENT_YEAR} if still active) |
| `activeEndYear` | Breakup year, or `null` if still active |
| `origin` | Ambient country label (not a ranking metric) |
| `photo` | Optional cover/photo under `/assets/bands/photos/` |
| `photoOk` | `true` when a real JPG exists |

## Tempo de duração

`longevityYears = endYear - formedYear` (mínimo 1). Se a banda ainda está ativa, `endYear = {PRESENT_YEAR}`.

## Honesty

Anos e longevidade são **aproximados** (hiatos, reformações e line-ups podem variar). Fotos costumam vir de Wikipedia/Commons.

## Regenerate

```bash
python3 scripts/generate_bands_dataset.py
python3 scripts/generate_bands_dataset.py --sync-photos
python3 scripts/enrich_catalog_photos.py --only=bands
python3 scripts/fill_missing_media.py --only=bands
```
""",
        encoding="utf-8",
    )


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    items = build_items()
    print(f"Building {len(items)} bands")
    enriched = enrich_photos(
        items,
        photos_dir=PHOTOS_DIR,
        asset_prefix=ASSET_PREFIX,
        label_key="name",
        placeholder_colors={
            "top": "#2a1a0c",
            "bottom": "#120c08",
            "accent": "#d4a05a",
            "text": "#f4ebe0",
        },
    )
    ok = sum(1 for b in enriched if b["photoOk"])
    write_dataset(
        META_PATH,
        {
            "version": 1,
            "count": len(enriched),
            "fields": {
                "formedYear": "Year the band formed",
                "longevityYears": f"Years from formation to breakup or {PRESENT_YEAR}",
                "photoOk": "True when a usable JPG exists",
            },
            "bands": enriched,
        },
    )
    write_readme()
    print(f"Wrote {len(enriched)} bands; photoOk={ok}")


if __name__ == "__main__":
    if "--sync-photos" in sys.argv:
        ok, bad = sync_photo_ok(META_PATH, PHOTOS_DIR, ASSET_PREFIX, "bands")
        print(f"Synced photoOk: true={ok} false={bad}")
    else:
        main()
