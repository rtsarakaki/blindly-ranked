#!/usr/bin/env python3
"""Generate actors catalog (Hollywood + Brazil) with Wikipedia photos + birthYear."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from asset_utils import enrich_photos, slugify, sync_photo_ok, write_dataset  # noqa: E402
from brazilian_screen_people import BRAZILIAN_ACTORS  # noqa: E402

OUT_DIR = ROOT / "frontend" / "public" / "assets" / "actors"
PHOTOS_DIR = OUT_DIR / "photos"
META_PATH = OUT_DIR / "actors.json"
README_PATH = OUT_DIR / "README.md"
TARGET_COUNT = 400
ASSET_PREFIX = "/assets/actors/photos"

# name, wikipediaTitle, birthYear (approximate OK)
ACTORS: list[tuple[str, str, int]] = [
    ("Tom Hanks", "Tom_Hanks", 1956),
    ("Leonardo DiCaprio", "Leonardo_DiCaprio", 1974),
    ("Denzel Washington", "Denzel_Washington", 1954),
    ("Brad Pitt", "Brad_Pitt", 1963),
    ("Robert Downey Jr.", "Robert_Downey_Jr.", 1965),
    ("Johnny Depp", "Johnny_Depp", 1963),
    ("Morgan Freeman", "Morgan_Freeman", 1937),
    ("Al Pacino", "Al_Pacino", 1940),
    ("Robert De Niro", "Robert_De_Niro", 1943),
    ("Tom Cruise", "Tom_Cruise", 1962),
    ("Will Smith", "Will_Smith", 1968),
    ("Matt Damon", "Matt_Damon", 1970),
    ("George Clooney", "George_Clooney", 1961),
    ("Harrison Ford", "Harrison_Ford", 1942),
    ("Samuel L. Jackson", "Samuel_L._Jackson", 1948),
    ("Christian Bale", "Christian_Bale", 1974),
    ("Hugh Jackman", "Hugh_Jackman", 1968),
    ("Keanu Reeves", "Keanu_Reeves", 1964),
    ("Ryan Gosling", "Ryan_Gosling", 1980),
    ("Chris Hemsworth", "Chris_Hemsworth", 1983),
    ("Chris Evans", "Chris_Evans_(actor)", 1981),
    ("Chris Pratt", "Chris_Pratt", 1979),
    ("Mark Ruffalo", "Mark_Ruffalo", 1967),
    ("Benedict Cumberbatch", "Benedict_Cumberbatch", 1976),
    ("Michael B. Jordan", "Michael_B._Jordan", 1987),
    ("Idris Elba", "Idris_Elba", 1972),
    ("Daniel Craig", "Daniel_Craig", 1968),
    ("Joaquin Phoenix", "Joaquin_Phoenix", 1974),
    ("Anthony Hopkins", "Anthony_Hopkins", 1937),
    ("Ian McKellen", "Ian_McKellen", 1939),
    ("Patrick Stewart", "Patrick_Stewart", 1940),
    ("Jake Gyllenhaal", "Jake_Gyllenhaal", 1980),
    ("Ryan Reynolds", "Ryan_Reynolds", 1976),
    ("Timothée Chalamet", "Timothée_Chalamet", 1995),
    ("Adam Driver", "Adam_Driver", 1983),
    ("Oscar Isaac", "Oscar_Isaac", 1979),
    ("Pedro Pascal", "Pedro_Pascal", 1975),
    ("Javier Bardem", "Javier_Bardem", 1969),
    ("Antonio Banderas", "Antonio_Banderas", 1960),
    ("Sean Connery", "Sean_Connery", 1930),
    ("Clint Eastwood", "Clint_Eastwood", 1930),
    ("Jack Nicholson", "Jack_Nicholson", 1937),
    ("Marlon Brando", "Marlon_Brando", 1924),
    ("Paul Newman", "Paul_Newman", 1925),
    ("Steve McQueen", "Steve_McQueen", 1930),
    ("Dustin Hoffman", "Dustin_Hoffman", 1937),
    ("Gene Hackman", "Gene_Hackman", 1930),
    ("Robin Williams", "Robin_Williams", 1951),
    ("Jim Carrey", "Jim_Carrey", 1962),
    ("Eddie Murphy", "Eddie_Murphy", 1961),
    ("Steve Carell", "Steve_Carell", 1962),
    ("Seth Rogen", "Seth_Rogen", 1982),
    ("Jonah Hill", "Jonah_Hill", 1983),
    ("Paul Rudd", "Paul_Rudd", 1969),
    ("Jason Statham", "Jason_Statham", 1967),
    ("Dwayne Johnson", "Dwayne_Johnson", 1972),
    ("Vin Diesel", "Vin_Diesel", 1967),
    ("Bruce Willis", "Bruce_Willis", 1955),
    ("Arnold Schwarzenegger", "Arnold_Schwarzenegger", 1947),
    ("Sylvester Stallone", "Sylvester_Stallone", 1946),
    ("Jackie Chan", "Jackie_Chan", 1954),
    ("Jet Li", "Jet_Li", 1963),
    ("Keanu Reeves", "Keanu_Reeves", 1964),
    ("Nicolas Cage", "Nicolas_Cage", 1964),
    ("John Travolta", "John_Travolta", 1954),
    ("Kevin Costner", "Kevin_Costner", 1955),
    ("Mel Gibson", "Mel_Gibson", 1956),
    ("Russell Crowe", "Russell_Crowe", 1964),
    ("Hugh Grant", "Hugh_Grant", 1960),
    ("Colin Firth", "Colin_Firth", 1960),
    ("Jude Law", "Jude_Law", 1972),
    ("Ewan McGregor", "Ewan_McGregor", 1971),
    ("Orlando Bloom", "Orlando_Bloom", 1977),
    ("Viggo Mortensen", "Viggo_Mortensen", 1958),
    ("Sean Penn", "Sean_Penn", 1960),
    ("Edward Norton", "Edward_Norton", 1969),
    ("Ralph Fiennes", "Ralph_Fiennes", 1962),
    ("Gary Oldman", "Gary_Oldman", 1958),
    ("Willem Dafoe", "Willem_Dafoe", 1955),
    ("Jeff Goldblum", "Jeff_Goldblum", 1952),
    ("Bill Murray", "Bill_Murray", 1950),
    ("Owen Wilson", "Owen_Wilson", 1968),
    ("Ben Stiller", "Ben_Stiller", 1965),
    ("Vince Vaughn", "Vince_Vaughn", 1970),
    ("Matthew McConaughey", "Matthew_McConaughey", 1969),
    ("Woody Harrelson", "Woody_Harrelson", 1961),
    ("John Goodman", "John_Goodman", 1952),
    ("Forest Whitaker", "Forest_Whitaker", 1961),
    ("Jamie Foxx", "Jamie_Foxx", 1967),
    ("Don Cheadle", "Don_Cheadle", 1964),
    ("Mahershala Ali", "Mahershala_Ali", 1974),
    ("Chadwick Boseman", "Chadwick_Boseman", 1976),
    ("John David Washington", "John_David_Washington", 1984),
    ("Lakeith Stanfield", "Lakeith_Stanfield", 1991),
    ("Dev Patel", "Dev_Patel", 1990),
    ("Riz Ahmed", "Riz_Ahmed", 1982),
    ("Andrew Garfield", "Andrew_Garfield", 1983),
    ("Tobey Maguire", "Tobey_Maguire", 1975),
    ("Tom Holland", "Tom_Holland", 1996),
    ("Austin Butler", "Austin_Butler", 1991),
    ("Barry Keoghan", "Barry_Keoghan", 1992),
    ("Cillian Murphy", "Cillian_Murphy", 1976),
    ("Glen Powell", "Glen_Powell", 1988),
    ("Jacob Elordi", "Jacob_Elordi", 1997),
    ("Paul Mescal", "Paul_Mescal", 1996),
    ("Jeremy Allen White", "Jeremy_Allen_White", 1991),
    ("Pedro Pascal", "Pedro_Pascal", 1975),
    ("Henry Cavill", "Henry_Cavill", 1983),
    ("Jason Momoa", "Jason_Momoa", 1979),
    ("Zachary Levi", "Zachary_Levi", 1980),
]


def load_existing() -> dict[str, dict]:
    if not META_PATH.exists():
        return {}
    data = json.loads(META_PATH.read_text(encoding="utf-8"))
    return {item["id"]: item for item in data.get("actors", []) if isinstance(item, dict)}


def build_actors() -> list[dict]:
    existing = load_existing()
    rows: list[tuple[str, str, int, str | None, str | None]] = [
        (name, wiki, birth_year, None, None) for name, wiki, birth_year in ACTORS
    ]
    rows.extend(
        (name, wiki, birth_year, "Brasil", pt_wiki)
        for name, wiki, pt_wiki, birth_year in BRAZILIAN_ACTORS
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
        """# Atores

`actors.json` — pool de **atores** (Hollywood e Brasil) para Blindly Ranked.

## Fields

| Field | Meaning |
| --- | --- |
| `name` | Display name |
| `birthYear` | Year of birth from the Wikipedia lead |
| `origin` | `Brasil` for the Brazilian pool; omitted for Hollywood |
| `heightCm` | Height in centimeters when the infobox lists it |
| `firstFilmYear` | Approximate year of first credited film |
| `photo` | Local path under `/assets/actors/photos/` |
| `photoOk` | `true` when a real JPG exists (not an SVG placeholder) |

## Honesty

Birth years come from Wikipedia leads. Heights and debut years are curated for gameplay and may be approximate. Photos prefer Wikimedia.

## Regenerate

```bash
python3 scripts/generate_actors_dataset.py
python3 scripts/generate_actors_dataset.py --sync-photos
python3 scripts/enrich_catalog_photos.py --only=actors
python3 scripts/fill_missing_media.py --only=actors
python3 scripts/enrich_hollywood_metrics.py
```
""",
        encoding="utf-8",
    )


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    actors = build_actors()
    print(f"Building {len(actors)} actors")
    enriched = enrich_photos(
        actors,
        photos_dir=PHOTOS_DIR,
        asset_prefix=ASSET_PREFIX,
        sleep_summary=0.8,
        sleep_download=0.45,
        placeholder_colors={
            "top": "#1d3557",
            "bottom": "#0b132b",
            "accent": "#457b9d",
            "text": "#f1faee",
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
            "actors": enriched,
        },
    )
    write_readme()
    print(f"Wrote {len(enriched)} actors; photoOk={ok}")


if __name__ == "__main__":
    if "--sync-photos" in sys.argv:
        ok, bad = sync_photo_ok(META_PATH, PHOTOS_DIR, ASSET_PREFIX, "actors")
        print(f"Synced photoOk: true={ok} false={bad}")
    else:
        main()
