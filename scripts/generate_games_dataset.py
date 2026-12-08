#!/usr/bin/env python3
"""Build the curated games catalog and fetch usable Wikipedia thumbnails."""

from __future__ import annotations

import json
import re
import unicodedata
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ASSET_ROOT = ROOT / "frontend" / "public" / "assets" / "games"
PHOTO_ROOT = ASSET_ROOT / "photos"
DATASET_PATH = ASSET_ROOT / "games.json"

RAW_GAMES = """
Pong|1972
Space Invaders|1978
Asteroids|1979
Pac-Man|1980
Donkey Kong|1981
Frogger|1981
Ms. Pac-Man|1982
Mario Bros.|1983
Tetris|1984
Duck Hunt|1984
Super Mario Bros.|1985
The Legend of Zelda|1986
Metroid|1986
Castlevania|1986
Contra|1987
Mega Man|1987
Final Fantasy|1987
Street Fighter|1987
Double Dragon|1987
Super Mario Bros. 3|1988
Prince of Persia|1989
SimCity|1989
Dr. Mario|1990
Sonic the Hedgehog|1991
Street Fighter II|1991
The Legend of Zelda: A Link to the Past|1991
Super Mario World|1990
Mortal Kombat|1992
Wolfenstein 3D|1992
Super Mario Kart|1992
Doom|1993
FIFA International Soccer|1993
Myst|1993
NBA Jam|1993
Warcraft: Orcs & Humans|1994
Donkey Kong Country|1994
Tekken|1994
The Need for Speed|1994
Chrono Trigger|1995
Command & Conquer|1995
Rayman|1995
Quake|1996
Pokémon Red/Green|1996
Resident Evil|1996
Tomb Raider|1996
Super Mario 64|1996
Crash Bandicoot|1996
Diablo|1996
Final Fantasy VII|1997
Gran Turismo|1997
Age of Empires|1997
GoldenEye 007|1997
StarCraft|1998
Half-Life|1998
Metal Gear Solid|1998
The Legend of Zelda: Ocarina of Time|1998
Resident Evil 2|1998
Pokémon Yellow|1998
Super Smash Bros.|1999
Silent Hill|1999
Tony Hawk's Pro Skater|1999
Counter-Strike|2000
The Sims|2000
Diablo II|2000
The Legend of Zelda: Majora's Mask|2000
Grand Theft Auto III|2001
Halo: Combat Evolved|2001
Max Payne|2001
Metal Gear Solid 2|2001
GTA: Vice City|2002
Warcraft III|2002
The Sims Online|2002
Need for Speed: Underground|2003
Call of Duty|2003
GTA: San Andreas|2004
World of Warcraft|2004
Half-Life 2|2004
God of War|2005
Resident Evil 4|2005
Guitar Hero|2005
Wii Sports|2006
Gears of War|2006
Assassin's Creed|2007
Call of Duty 4: Modern Warfare|2007
GTA IV|2008
Minecraft|2009
Angry Birds|2009
Red Dead Redemption|2010
The Elder Scrolls V: Skyrim|2011
The Last of Us|2013
Grand Theft Auto V|2013
The Witcher 3: Wild Hunt|2015
Overwatch|2016
Pokémon GO|2016
Fortnite|2017
PUBG: Battlegrounds|2017
Red Dead Redemption 2|2018
Sekiro: Shadows Die Twice|2019
Elden Ring|2022
Baldur's Gate 3|2023
""".strip()

SEARCH_ALIASES = {
    "Pokémon Red/Green": "Pokémon Red, Blue, and Yellow video game",
    "GTA: Vice City": "Grand Theft Auto Vice City video game",
    "GTA: San Andreas": "Grand Theft Auto San Andreas video game",
    "GTA IV": "Grand Theft Auto IV video game",
    "PUBG: Battlegrounds": "PUBG Battlegrounds video game",
}


def slugify(value: str) -> str:
    normalized = unicodedata.normalize("NFKD", value)
    ascii_value = normalized.encode("ascii", "ignore").decode("ascii").lower()
    return re.sub(r"[^a-z0-9]+", "-", ascii_value).strip("-")


def wikipedia_image(title: str) -> tuple[str | None, str | None]:
    query = SEARCH_ALIASES.get(title, f"{title} video game")
    params = urllib.parse.urlencode(
        {
            "action": "query",
            "generator": "search",
            "gsrsearch": query,
            "gsrlimit": 5,
            "prop": "pageimages",
            "piprop": "thumbnail",
            "pithumbsize": 640,
            "format": "json",
            "formatversion": 2,
        }
    )
    request = urllib.request.Request(
        f"https://en.wikipedia.org/w/api.php?{params}",
        headers={"User-Agent": "BlindlyRankedCatalog/1.0 (local asset builder)"},
    )
    with urllib.request.urlopen(request, timeout=20) as response:
        payload = json.load(response)
    pages = payload.get("query", {}).get("pages", [])
    for page in pages:
        source = page.get("thumbnail", {}).get("source")
        if source:
            return str(source), str(page.get("title", title))
    return None, None


def openverse_image(title: str) -> tuple[str | None, str | None]:
    params = urllib.parse.urlencode(
        {
            "q": f'"{title}" video game',
            "source": "wikimedia",
            "page_size": 5,
            "mature": "false",
        }
    )
    request = urllib.request.Request(
        f"https://api.openverse.org/v1/images/?{params}",
        headers={"User-Agent": "BlindlyRankedCatalog/1.0 (local asset builder)"},
    )
    with urllib.request.urlopen(request, timeout=20) as response:
        payload = json.load(response)
    for result in payload.get("results", []):
        filesize = result.get("filesize")
        if isinstance(filesize, int) and filesize > 5_000_000:
            continue
        source = result.get("url") or result.get("thumbnail")
        if source:
            label = result.get("title") or title
            return str(source), str(label)
    return None, None


def download_image(url: str, destination: Path) -> bool:
    request = urllib.request.Request(
        url,
        headers={"User-Agent": "BlindlyRankedCatalog/1.0 (local asset builder)"},
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        content_type = response.headers.get("Content-Type", "")
        data = response.read()
    if not content_type.startswith("image/") or len(data) < 4_000:
        return False
    destination.write_bytes(data)
    return True


def main() -> None:
    PHOTO_ROOT.mkdir(parents=True, exist_ok=True)
    games: list[dict[str, object]] = []
    previous: dict[str, dict[str, object]] = {}
    if DATASET_PATH.exists():
        existing = json.loads(DATASET_PATH.read_text(encoding="utf-8"))
        previous = {
            str(item["id"]): item for item in existing.get("games", [])
        }

    def build_game(entry: tuple[int, str]) -> dict[str, object]:
        index, row = entry
        title, year_text = row.rsplit("|", 1)
        year = int(year_text)
        game_id = f"{slugify(title)}-{year}"
        destination = PHOTO_ROOT / f"{game_id}.jpg"
        old_item = previous.get(game_id, {})
        source = old_item.get("photoSource")
        wikipedia_title = old_item.get("wikipediaTitle")
        photo_ok = destination.exists() and destination.stat().st_size >= 4_000

        if not photo_ok:
            try:
                source, wikipedia_title = openverse_image(title)
                if source:
                    photo_ok = download_image(str(source), destination)
            except (OSError, ValueError, json.JSONDecodeError) as error:
                print(f"[{index:03d}] {title} (Openverse): {error}")

        if not photo_ok:
            try:
                source, wikipedia_title = wikipedia_image(title)
                if source:
                    photo_ok = download_image(str(source), destination)
            except (OSError, ValueError, json.JSONDecodeError) as error:
                print(f"[{index:03d}] {title} (Wikipedia): {error}")

        if not photo_ok:
            destination.unlink(missing_ok=True)

        print(f"[{index:03d}] {'ok' if photo_ok else 'missing'} {title}")
        return {
            "id": game_id,
            "title": title,
            "name": title,
            "releaseYear": year,
            "photo": f"/assets/games/photos/{game_id}.jpg",
            "photoOk": photo_ok,
            "wikipediaTitle": wikipedia_title,
            "photoSource": source,
        }

    entries = list(enumerate(RAW_GAMES.splitlines(), start=1))
    with ThreadPoolExecutor(max_workers=8) as executor:
        games = list(executor.map(build_game, entries))

    ready = sum(game["photoOk"] is True for game in games)
    payload = {
        "version": 1,
        "count": len(games),
        "photoReadyCount": ready,
        "fields": {
            "releaseYear": "Original release year",
            "photoOk": "True only when a usable local image exists",
        },
        "games": games,
    }
    DATASET_PATH.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"Wrote {len(games)} games ({ready} with photos) to {DATASET_PATH}")


if __name__ == "__main__":
    main()
