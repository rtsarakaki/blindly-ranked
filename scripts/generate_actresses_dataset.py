#!/usr/bin/env python3
"""Generate actresses catalog (Hollywood + Brazil) with Wikipedia photos + birthYear."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from asset_utils import enrich_photos, slugify, sync_photo_ok, write_dataset  # noqa: E402
from brazilian_screen_people import BRAZILIAN_ACTRESSES  # noqa: E402

OUT_DIR = ROOT / "frontend" / "public" / "assets" / "actresses"
PHOTOS_DIR = OUT_DIR / "photos"
META_PATH = OUT_DIR / "actresses.json"
README_PATH = OUT_DIR / "README.md"
TARGET_COUNT = 400
ASSET_PREFIX = "/assets/actresses/photos"

ACTRESSES: list[tuple[str, str, int]] = [
    ("Meryl Streep", "Meryl_Streep", 1949),
    ("Scarlett Johansson", "Scarlett_Johansson", 1984),
    ("Jennifer Lawrence", "Jennifer_Lawrence", 1990),
    ("Natalie Portman", "Natalie_Portman", 1981),
    ("Emma Stone", "Emma_Stone", 1988),
    ("Anne Hathaway", "Anne_Hathaway", 1982),
    ("Sandra Bullock", "Sandra_Bullock", 1964),
    ("Julia Roberts", "Julia_Roberts", 1967),
    ("Nicole Kidman", "Nicole_Kidman", 1967),
    ("Cate Blanchett", "Cate_Blanchett", 1969),
    ("Charlize Theron", "Charlize_Theron", 1975),
    ("Angelina Jolie", "Angelina_Jolie", 1975),
    ("Halle Berry", "Halle_Berry", 1966),
    ("Viola Davis", "Viola_Davis", 1965),
    ("Michelle Yeoh", "Michelle_Yeoh", 1962),
    ("Zoe Saldaña", "Zoe_Saldaña", 1978),
    ("Gal Gadot", "Gal_Gadot", 1985),
    ("Margot Robbie", "Margot_Robbie", 1990),
    ("Zendaya", "Zendaya", 1996),
    ("Florence Pugh", "Florence_Pugh", 1996),
    ("Anya Taylor-Joy", "Anya_Taylor-Joy", 1996),
    ("Saoirse Ronan", "Saoirse_Ronan", 1994),
    ("Emma Watson", "Emma_Watson", 1990),
    ("Keira Knightley", "Keira_Knightley", 1985),
    ("Kate Winslet", "Kate_Winslet", 1975),
    ("Helen Mirren", "Helen_Mirren", 1945),
    ("Judi Dench", "Judi_Dench", 1934),
    ("Maggie Smith", "Maggie_Smith", 1934),
    ("Julianne Moore", "Julianne_Moore", 1960),
    ("Amy Adams", "Amy_Adams", 1974),
    ("Jessica Chastain", "Jessica_Chastain", 1977),
    ("Reese Witherspoon", "Reese_Witherspoon", 1976),
    ("Jennifer Aniston", "Jennifer_Aniston", 1969),
    ("Courteney Cox", "Courteney_Cox", 1964),
    ("Lisa Kudrow", "Lisa_Kudrow", 1963),
    ("Sarah Jessica Parker", "Sarah_Jessica_Parker", 1965),
    ("Gwyneth Paltrow", "Gwyneth_Paltrow", 1972),
    ("Cameron Diaz", "Cameron_Diaz", 1972),
    ("Drew Barrymore", "Drew_Barrymore", 1975),
    ("Winona Ryder", "Winona_Ryder", 1971),
    ("Uma Thurman", "Uma_Thurman", 1970),
    ("Penélope Cruz", "Penélope_Cruz", 1974),
    ("Salma Hayek", "Salma_Hayek", 1966),
    ("Jennifer Lopez", "Jennifer_Lopez", 1969),
    ("Eva Mendes", "Eva_Mendes", 1974),
    ("Rachel McAdams", "Rachel_McAdams", 1978),
    ("Blake Lively", "Blake_Lively", 1987),
    ("Emily Blunt", "Emily_Blunt", 1983),
    ("Rosamund Pike", "Rosamund_Pike", 1979),
    ("Rebecca Ferguson", "Rebecca_Ferguson", 1983),
    ("Lupita Nyong'o", "Lupita_Nyong'o", 1983),
    ("Janelle Monáe", "Janelle_Monáe", 1985),
    ("Tessa Thompson", "Tessa_Thompson", 1983),
    ("Brie Larson", "Brie_Larson", 1989),
    ("Elizabeth Olsen", "Elizabeth_Olsen", 1989),
    ("Sophie Turner", "Sophie_Turner", 1996),
    ("Maisie Williams", "Maisie_Williams", 1997),
    ("Millie Bobby Brown", "Millie_Bobby_Brown", 2004),
    ("Sydney Sweeney", "Sydney_Sweeney", 1997),
    ("Jenna Ortega", "Jenna_Ortega", 2002),
    ("Ariana Grande", "Ariana_Grande", 1993),
    ("Lady Gaga", "Lady_Gaga", 1986),
    ("Beyoncé", "Beyoncé", 1981),
    ("Rihanna", "Rihanna", 1988),
    ("Kirsten Dunst", "Kirsten_Dunst", 1982),
    ("Carey Mulligan", "Carey_Mulligan", 1985),
    ("Olivia Colman", "Olivia_Colman", 1974),
    ("Emma Thompson", "Emma_Thompson", 1959),
    ("Sigourney Weaver", "Sigourney_Weaver", 1949),
    ("Glenn Close", "Glenn_Close", 1947),
    ("Susan Sarandon", "Susan_Sarandon", 1946),
    ("Diane Keaton", "Diane_Keaton", 1946),
    ("Whoopi Goldberg", "Whoopi_Goldberg", 1955),
    ("Oprah Winfrey", "Oprah_Winfrey", 1954),
    ("Angela Bassett", "Angela_Bassett", 1958),
    ("Octavia Spencer", "Octavia_Spencer", 1970),
    ("Taraji P. Henson", "Taraji_P._Henson", 1970),
    ("Regina King", "Regina_King", 1971),
    ("Kerry Washington", "Kerry_Washington", 1977),
    ("Zoe Kravitz", "Zoe_Kravitz", 1988),
    ("Laura Dern", "Laura_Dern", 1967),
    ("Tilda Swinton", "Tilda_Swinton", 1960),
    ("Frances McDormand", "Frances_McDormand", 1957),
    ("Melissa McCarthy", "Melissa_McCarthy", 1970),
    ("Kristen Wiig", "Kristen_Wiig", 1973),
    ("Tina Fey", "Tina_Fey", 1970),
    ("Amy Poehler", "Amy_Poehler", 1971),
    ("Awkwafina", "Awkwafina", 1988),
    ("Constance Wu", "Constance_Wu", 1982),
    ("Gemma Chan", "Gemma_Chan", 1982),
    ("Sandra Oh", "Sandra_Oh", 1971),
    ("Lucy Liu", "Lucy_Liu", 1968),
    ("Zhang Ziyi", "Zhang_Ziyi", 1979),
    ("Gong Li", "Gong_Li", 1965),
    ("Priyanka Chopra", "Priyanka_Chopra", 1982),
    ("Deepika Padukone", "Deepika_Padukone", 1986),
    ("Ana de Armas", "Ana_de_Armas", 1988),
    ("Eiza González", "Eiza_González", 1990),
    ("Daisy Ridley", "Daisy_Ridley", 1992),
    ("Felicity Jones", "Felicity_Jones", 1983),
    ("Karen Gillan", "Karen_Gillan", 1987),
    ("Hayley Atwell", "Hayley_Atwell", 1982),
    ("Jennifer Connelly", "Jennifer_Connelly", 1970),
    ("Rachel Weisz", "Rachel_Weisz", 1970),
    ("Helena Bonham Carter", "Helena_Bonham_Carter", 1966),
]


def load_existing() -> dict[str, dict]:
    if not META_PATH.exists():
        return {}
    data = json.loads(META_PATH.read_text(encoding="utf-8"))
    return {
        item["id"]: item for item in data.get("actresses", []) if isinstance(item, dict)
    }


def build_actresses() -> list[dict]:
    existing = load_existing()
    rows: list[tuple[str, str, int, str | None, str | None]] = [
        (name, wiki, birth_year, None, None) for name, wiki, birth_year in ACTRESSES
    ]
    rows.extend(
        (name, wiki, birth_year, "Brasil", pt_wiki)
        for name, wiki, pt_wiki, birth_year in BRAZILIAN_ACTRESSES
    )
    seen: set[str] = set()
    out: list[dict] = []
    for name, wiki, birth_year, origin, pt_wiki in rows:
        key = slugify(name)
        if key in seen:
            continue
        seen.add(key)
        prev = existing.get(key) or {}
        item: dict = {
            "id": key,
            "name": name,
            "wikipediaTitle": wiki,
            "birthYear": birth_year,
            "heightCm": None,
            "firstFilmYear": None,
            "photo": f"{ASSET_PREFIX}/{key}.jpg",
            "photoSource": prev.get("photoSource"),
            "photoOk": False,
        }
        if origin:
            item["origin"] = origin
        if pt_wiki:
            item["wikiFallbacks"] = [["pt", pt_wiki]]
        out.append(item)
        if len(out) >= TARGET_COUNT:
            break
    return out


def write_readme() -> None:
    README_PATH.write_text(
        """# Atrizes

`actresses.json` — pool de **atrizes** (Hollywood e Brasil) para Blindly Ranked.

## Fields

| Field | Meaning |
| --- | --- |
| `name` | Display name |
| `birthYear` | Year of birth from the Wikipedia lead |
| `origin` | `Brasil` for the Brazilian pool; omitted for Hollywood |
| `heightCm` | Height in centimeters when the infobox lists it |
| `firstFilmYear` | Approximate year of first credited film |
| `photo` | Local path under `/assets/actresses/photos/` |
| `photoOk` | `true` when a real JPG exists (not an SVG placeholder) |

## Honesty

Birth years come from Wikipedia leads. Heights and debut years are curated for gameplay and may be approximate. Photos prefer Wikimedia.

## Regenerate

```bash
python3 scripts/generate_actresses_dataset.py
python3 scripts/generate_actresses_dataset.py --sync-photos
python3 scripts/enrich_catalog_photos.py --only=actresses
python3 scripts/fill_missing_media.py --only=actresses
python3 scripts/enrich_hollywood_metrics.py
```
""",
        encoding="utf-8",
    )


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    items = build_actresses()
    print(f"Building {len(items)} actresses")
    enriched = enrich_photos(
        items,
        photos_dir=PHOTOS_DIR,
        asset_prefix=ASSET_PREFIX,
        sleep_summary=0.8,
        sleep_download=0.45,
        placeholder_colors={
            "top": "#6d2e46",
            "bottom": "#2b1d2e",
            "accent": "#c77a8a",
            "text": "#fceef2",
        },
    )
    ok = sum(1 for a in enriched if a["photoOk"])
    write_dataset(
        META_PATH,
        {
            "version": 1,
            "count": len(enriched),
            "fields": {
                "birthYear": "Approximate year of birth for ranking gameplay",
                "photoOk": "True when a usable JPG exists under photos/",
            },
            "actresses": enriched,
        },
    )
    write_readme()
    print(f"Wrote {len(enriched)} actresses; photoOk={ok}")


if __name__ == "__main__":
    if "--sync-photos" in sys.argv:
        ok, bad = sync_photo_ok(META_PATH, PHOTOS_DIR, ASSET_PREFIX, "actresses")
        print(f"Synced photoOk: true={ok} false={bad}")
    else:
        main()
