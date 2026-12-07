#!/usr/bin/env python3
"""Strengthen football catalog with national-team (seleção) players.

Prioritizes Brazilian senior men's capped stars, tags `nationalTeams`,
replaces weaker/club-backup entries when at capacity, then fetches photos
for newcomers via the multi-source filler helpers.
"""

from __future__ import annotations

import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from asset_utils import is_usable_jpg, write_placeholder  # noqa: E402

META_PATH = ROOT / "frontend" / "public" / "assets" / "players" / "players.json"
PHOTOS_DIR = ROOT / "frontend" / "public" / "assets" / "players" / "photos"
UA = "BlindlyRankedBot/1.2 (educational; seleção enrich)"
TARGET = 520
MIN_BYTES = 1000

# Prefer dropping these when making room (club backups / fringe / weak NT claim).
DROP_IDS = {
    "sven-ulreich",
    "roman-weidenfeller",
    "rene-adler",
    "kevin-trapp",
    "bernd-leno",
    "gregor-kobel",
    "nick-pope",
    "andres-palop",
    "santiago-canizares",
    "diego-costa-gk",
    "igor-paixao",
    "marcos-leonardo",
    "angelo-gabriel",
    "andrey-santos",
    "packie-bonner",
    "bruce-grobbelaar",
    "hans-tilkowski",
    "harald-schumacher",
    "andreas-kopke",
    "jens-lehmann",
    "neville-southall",
    "ray-clemence",
    "joe-hart",
    "pepe-reina",
    "sergio-romero",
    "unai-simon",
    "yann-sommer",
    "mike-maignan",
    "jordan-pickford",
}

# name, wikipediaTitle, position, nationality, goals, appearances, cleanSheets|None, birthYear|None, nationalTeams
BRAZIL_SELECAO: list[tuple[str, str, str, str, int, int, int | None, int | None, list[str]]] = [
    ("Gilmar", "Gilmar", "GK", "Brazil", 0, 650, 250, 1930, ["Brazil"]),
    ("Barbosa", "Moacyr_Barbosa", "GK", "Brazil", 0, 480, 160, 1921, ["Brazil"]),
    ("Émerson Leão", "Émerson_Leão", "GK", "Brazil", 0, 720, 240, 1949, ["Brazil"]),
    ("Marcos", "Marcos_(footballer,_born_1973)", "GK", "Brazil", 0, 550, 200, 1973, ["Brazil"]),
    ("Weverton", "Weverton_(footballer,_born_1987)", "GK", "Brazil", 0, 450, 160, 1987, ["Brazil"]),
    ("Castilho", "Carlos_José_Castilho", "GK", "Brazil", 0, 700, 220, 1927, ["Brazil"]),
    ("Carlos Germano", "Carlos_Germano", "GK", "Brazil", 0, 420, 140, 1970, ["Brazil"]),
    ("Nilton Santos", "Nílton_Santos", "DF", "Brazil", 15, 720, None, 1925, ["Brazil"]),
    ("Djalma Santos", "Djalma_Santos", "DF", "Brazil", 10, 900, None, 1929, ["Brazil"]),
    ("Bellini", "Hilderaldo_Bellini", "DF", "Brazil", 5, 450, None, 1930, ["Brazil"]),
    ("Orlando Peçanha", "Orlando_Peçanha_de_Carvalho", "DF", "Brazil", 5, 400, None, 1935, ["Brazil"]),
    ("Brito", "Hércules_Brito_Ruiz", "DF", "Brazil", 5, 380, None, 1939, ["Brazil"]),
    ("Domingos da Guia", "Domingos_da_Guia", "DF", "Brazil", 5, 500, None, 1912, ["Brazil"]),
    ("Branco", "Branco_(footballer)", "DF", "Brazil", 15, 450, None, 1964, ["Brazil"]),
    ("Aldair", "Aldair", "DF", "Brazil", 20, 650, None, 1965, ["Brazil"]),
    ("Júnior", "Leovegildo_Lins_da_Gama_Júnior", "DF", "Brazil", 25, 700, None, 1954, ["Brazil"]),
    ("Leonardo Araújo", "Leonardo_Araújo", "MF", "Brazil", 55, 450, None, 1969, ["Brazil"]),
    ("Roque Júnior", "Roque_Júnior", "DF", "Brazil", 5, 350, None, 1976, ["Brazil"]),
    ("David Luiz", "David_Luiz", "DF", "Brazil", 40, 650, None, 1987, ["Brazil"]),
    ("Miranda", "João_Miranda", "DF", "Brazil", 15, 550, None, 1984, ["Brazil"]),
    ("Éder Militão", "Éder_Militão", "DF", "Brazil", 15, 280, None, 1998, ["Brazil"]),
    ("Alex Sandro", "Alex_Sandro", "DF", "Brazil", 20, 500, None, 1991, ["Brazil"]),
    ("Danilo", "Danilo_(footballer,_born_1991)", "DF", "Brazil", 20, 480, None, 1991, ["Brazil"]),
    ("Filipe Luís", "Filipe_Luís", "DF", "Brazil", 15, 550, None, 1985, ["Brazil"]),
    ("Bremer", "Bremer_(footballer)", "DF", "Brazil", 10, 250, None, 1997, ["Brazil"]),
    ("Gabriel Magalhães", "Gabriel_Magalhães", "DF", "Brazil", 10, 220, None, 1997, ["Brazil"]),
    ("Didi", "Didi_(footballer,_born_1928)", "MF", "Brazil", 70, 650, None, 1928, ["Brazil"]),
    ("Gérson", "Gérson", "MF", "Brazil", 60, 500, None, 1941, ["Brazil"]),
    ("Zagallo", "Mário_Zagallo", "FW", "Brazil", 40, 400, None, 1931, ["Brazil"]),
    ("Toninho Cerezo", "Toninho_Cerezo", "MF", "Brazil", 80, 650, None, 1955, ["Brazil"]),
    ("Dunga", "Dunga", "MF", "Brazil", 15, 450, None, 1963, ["Brazil"]),
    ("Mauro Silva", "Mauro_Silva", "MF", "Brazil", 10, 500, None, 1968, ["Brazil"]),
    ("Gilberto Silva", "Gilberto_Silva", "MF", "Brazil", 15, 550, None, 1976, ["Brazil"]),
    ("Emerson", "Emerson_(footballer,_born_1976)", "MF", "Brazil", 30, 550, None, 1976, ["Brazil"]),
    ("Raí", "Raí", "MF", "Brazil", 120, 500, None, 1965, ["Brazil"]),
    ("José Altafini", "José_Altafini", "FW", "Brazil", 300, 700, None, 1938, ["Brazil"]),
    ("Zizinho", "Zizinho", "MF", "Brazil", 150, 550, None, 1921, ["Brazil"]),
    ("Leônidas", "Leônidas_da_Silva", "FW", "Brazil", 250, 500, None, 1913, ["Brazil"]),
    ("Ademir", "Ademir_de_Menezes", "FW", "Brazil", 200, 450, None, 1922, ["Brazil"]),
    ("Pepe", "Pepe_(footballer,_born_1935)", "FW", "Brazil", 250, 600, None, 1935, ["Brazil"]),
    ("Roberto Dinamite", "Roberto_Dinamite", "FW", "Brazil", 450, 800, None, 1954, ["Brazil"]),
    ("Edmundo", "Edmundo_(footballer)", "FW", "Brazil", 250, 550, None, 1971, ["Brazil"]),
    ("Amoroso", "Márcio_Amoroso", "FW", "Brazil", 200, 450, None, 1974, ["Brazil"]),
    ("Denílson", "Denílson_de_Oliveira_Araújo", "MF", "Brazil", 60, 500, None, 1977, ["Brazil"]),
    ("Djalminha", "Djalminha", "MF", "Brazil", 100, 400, None, 1970, ["Brazil"]),
    ("Ramires", "Ramires", "MF", "Brazil", 50, 450, None, 1987, ["Brazil"]),
    ("Paulinho", "Paulinho_(footballer,_born_1988)", "MF", "Brazil", 80, 500, None, 1988, ["Brazil"]),
    ("Fernandinho", "Fernandinho_(footballer,_born_1985)", "MF", "Brazil", 50, 700, None, 1985, ["Brazil"]),
    ("Renato Augusto", "Renato_Augusto", "MF", "Brazil", 60, 500, None, 1988, ["Brazil"]),
    ("Bruno Guimarães", "Bruno_Guimarães", "MF", "Brazil", 25, 280, None, 1997, ["Brazil"]),
    ("Lucas Paquetá", "Lucas_Paquetá", "MF", "Brazil", 40, 280, None, 1997, ["Brazil"]),
    ("Éverton Ribeiro", "Éverton_Ribeiro", "MF", "Brazil", 60, 550, None, 1989, ["Brazil"]),
    ("Diego Tardelli", "Diego_Tardelli", "FW", "Brazil", 150, 450, None, 1985, ["Brazil"]),
    ("Alexandre Pato", "Alexandre_Pato", "FW", "Brazil", 150, 400, None, 1989, ["Brazil"]),
    ("Gabigol", "Gabriel_Barbosa", "FW", "Brazil", 200, 400, None, 1996, ["Brazil"]),
    ("Pedro", "Pedro_(footballer,_born_1997)", "FW", "Brazil", 120, 250, None, 1997, ["Brazil"]),
    ("Savinho", "Sávio_(footballer,_born_2004)", "FW", "Brazil", 20, 100, None, 2004, ["Brazil"]),
    ("Josimar", "Josimar", "DF", "Brazil", 5, 300, None, 1961, ["Brazil"]),
    ("Mazinho", "Mazinho", "MF", "Brazil", 15, 450, None, 1966, ["Brazil"]),
    ("Zinho", "Zinho", "MF", "Brazil", 50, 500, None, 1967, ["Brazil"]),
    ("Müller", "Müller_(footballer)", "FW", "Brazil", 180, 500, None, 1966, ["Brazil"]),
    ("Romário", "Romário", "FW", "Brazil", 780, 900, None, 1966, ["Brazil"]),
    ("Bebeto", "Bebeto", "FW", "Brazil", 350, 650, None, 1964, ["Brazil"]),
    ("Rivaldo", "Rivaldo", "MF", "Brazil", 350, 750, None, 1972, ["Brazil"]),
    ("Ronaldo", "Ronaldo_(Brazilian_footballer)", "FW", "Brazil", 414, 616, None, 1976, ["Brazil"]),
    ("Ronaldinho", "Ronaldinho", "MF", "Brazil", 280, 650, None, 1980, ["Brazil"]),
    ("Kaká", "Kaká", "MF", "Brazil", 160, 550, None, 1982, ["Brazil"]),
    ("Neymar", "Neymar", "FW", "Brazil", 430, 700, None, 1992, ["Brazil"]),
    ("Pelé", "Pelé", "FW", "Brazil", 1283, 1363, None, 1940, ["Brazil"]),
    ("Garrincha", "Garrincha", "FW", "Brazil", 232, 581, None, 1933, ["Brazil"]),
    ("Zico", "Zico", "MF", "Brazil", 476, 736, None, 1953, ["Brazil"]),
    ("Socrates", "Sócrates", "MF", "Brazil", 150, 450, None, 1954, ["Brazil"]),
    ("Jairzinho", "Jairzinho", "FW", "Brazil", 160, 450, None, 1944, ["Brazil"]),
    ("Tostão", "Tostão", "FW", "Brazil", 150, 400, None, 1947, ["Brazil"]),
    ("Rivellino", "Rivellino", "MF", "Brazil", 200, 500, None, 1946, ["Brazil"]),
    ("Vavá", "Vavá", "FW", "Brazil", 150, 400, None, 1934, ["Brazil"]),
    ("Careca", "Careca", "FW", "Brazil", 270, 500, None, 1960, ["Brazil"]),
    ("Falcão", "Paulo_Roberto_Falcão", "MF", "Brazil", 80, 450, None, 1953, ["Brazil"]),
    ("Juninho Pernambucano", "Juninho_Pernambucano", "MF", "Brazil", 130, 550, None, 1975, ["Brazil"]),
    ("Roberto Carlos", "Roberto_Carlos", "DF", "Brazil", 113, 1100, None, 1973, ["Brazil"]),
    ("Cafu", "Cafu", "DF", "Brazil", 60, 850, None, 1970, ["Brazil"]),
    ("Thiago Silva", "Thiago_Silva", "DF", "Brazil", 40, 750, None, 1984, ["Brazil"]),
    ("Casemiro", "Casemiro", "MF", "Brazil", 60, 650, None, 1992, ["Brazil"]),
    ("Alisson", "Alisson_Becker", "GK", "Brazil", 1, 450, 180, 1992, ["Brazil"]),
    ("Ederson", "Ederson_(footballer,_born_1993)", "GK", "Brazil", 1, 420, 160, 1993, ["Brazil"]),
    ("Marquinhos", "Marquinhos", "DF", "Brazil", 20, 450, None, 1994, ["Brazil"]),
    ("Vinícius Júnior", "Vinícius_Júnior", "FW", "Brazil", 100, 350, None, 2000, ["Brazil"]),
    ("Rodrygo", "Rodrygo", "FW", "Brazil", 70, 280, None, 2001, ["Brazil"]),
    ("Richarlison", "Richarlison", "FW", "Brazil", 90, 350, None, 1997, ["Brazil"]),
    ("Raphinha", "Raphinha", "FW", "Brazil", 50, 280, None, 1996, ["Brazil"]),
    ("Gabriel Jesus", "Gabriel_Jesus", "FW", "Brazil", 100, 350, None, 1997, ["Brazil"]),
    ("Philippe Coutinho", "Philippe_Coutinho", "MF", "Brazil", 100, 450, None, 1992, ["Brazil"]),
    ("Roberto Firmino", "Roberto_Firmino", "FW", "Brazil", 150, 500, None, 1991, ["Brazil"]),
    ("Hulk", "Hulk_(footballer)", "FW", "Brazil", 200, 550, None, 1986, ["Brazil"]),
    ("Luis Fabiano", "Luís_Fabiano", "FW", "Brazil", 250, 500, None, 1980, ["Brazil"]),
    ("Adriano", "Adriano_(footballer,_born_1982)", "FW", "Brazil", 200, 400, None, 1982, ["Brazil"]),
    ("Robinho", "Robinho", "FW", "Brazil", 180, 500, None, 1984, ["Brazil"]),
    ("Diego", "Diego_(footballer,_born_1985)", "MF", "Brazil", 100, 500, None, 1985, ["Brazil"]),
    ("Oscar", "Oscar_(footballer,_born_1991)", "MF", "Brazil", 80, 450, None, 1991, ["Brazil"]),
    ("Willian", "Willian_(footballer,_born_1988)", "MF", "Brazil", 80, 550, None, 1988, ["Brazil"]),
    ("Lucas Moura", "Lucas_Moura", "FW", "Brazil", 100, 450, None, 1992, ["Brazil"]),
    ("Fabinho", "Fabinho_(footballer,_born_1993)", "MF", "Brazil", 20, 400, None, 1993, ["Brazil"]),
    ("Arthur Melo", "Arthur_Melo", "MF", "Brazil", 10, 250, None, 1996, ["Brazil"]),
    ("Antony", "Antony_(footballer,_born_2000)", "FW", "Brazil", 40, 200, None, 2000, ["Brazil"]),
    ("Endrick", "Endrick_(footballer,_born_2006)", "FW", "Brazil", 30, 100, None, 2006, ["Brazil"]),
    ("Fred", "Fred_(footballer,_born_1983)", "FW", "Brazil", 250, 550, None, 1983, ["Brazil"]),
    ("Alex", "Alex_(footballer,_born_1977)", "MF", "Brazil", 180, 550, None, 1977, ["Brazil"]),
    ("Maicon", "Maicon_(footballer,_born_1981)", "DF", "Brazil", 25, 550, None, 1981, ["Brazil"]),
    ("Marcelo", "Marcelo_(footballer,_born_1988)", "DF", "Brazil", 40, 650, None, 1988, ["Brazil"]),
    ("Lucio", "Lúcio", "DF", "Brazil", 30, 600, None, 1978, ["Brazil"]),
    ("Juan", "Juan_(footballer,_born_1979)", "DF", "Brazil", 15, 500, None, 1979, ["Brazil"]),
    ("Dani Alves", "Dani_Alves", "DF", "Brazil", 55, 900, None, 1983, ["Brazil"]),
    ("Carlos Alberto Torres", "Carlos_Alberto_Torres", "DF", "Brazil", 40, 550, None, 1944, ["Brazil"]),
    ("Cláudio Taffarel", "Cláudio_Taffarel", "GK", "Brazil", 0, 550, 180, 1966, ["Brazil"]),
    ("Rogério Ceni", "Rogério_Ceni", "GK", "Brazil", 131, 1237, 380, 1973, ["Brazil"]),
    ("Júlio César", "Júlio_César_(footballer,_born_1979)", "GK", "Brazil", 0, 650, 220, 1979, ["Brazil"]),
    ("Dida", "Dida_(footballer)", "GK", "Brazil", 0, 620, 200, 1973, ["Brazil"]),
    ("Cássio", "Cássio_(footballer,_born_1987)", "GK", "Brazil", 0, 650, 250, 1987, ["Brazil"]),
    ("Diego Alves", "Diego_Alves", "GK", "Brazil", 0, 450, 140, 1985, ["Brazil"]),
]


def slugify(name: str) -> str:
    s = name.lower()
    s = s.replace("'", "").replace(".", "")
    s = re.sub(r"[àáâãäå]", "a", s)
    s = re.sub(r"[èéêë]", "e", s)
    s = re.sub(r"[ìíîï]", "i", s)
    s = re.sub(r"[òóôõö]", "o", s)
    s = re.sub(r"[ùúûü]", "u", s)
    s = re.sub(r"[ñ]", "n", s)
    s = re.sub(r"[ç]", "c", s)
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
    return s


def fetch_thumb(title: str, lang: str = "en") -> str | None:
    url = f"https://{lang}.wikipedia.org/api/rest_v1/page/summary/" + urllib.parse.quote(
        title.replace(" ", "_")
    )
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
    except (urllib.error.HTTPError, urllib.error.URLError, TimeoutError, json.JSONDecodeError):
        return None
    thumb = payload.get("thumbnail") or {}
    source = thumb.get("source")
    if isinstance(source, str) and source:
        return source.split("?")[0]
    return None


def download(url: str, dest: Path) -> bool:
    req = urllib.request.Request(
        url.split("?")[0],
        headers={"User-Agent": UA, "Referer": "https://en.wikipedia.org/", "Accept": "image/*,*/*"},
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = resp.read()
    except (urllib.error.HTTPError, urllib.error.URLError, TimeoutError):
        return False
    if len(data) < MIN_BYTES:
        return False
    dest.write_bytes(data)
    return True


def ensure_photo(player: dict) -> None:
    pid = player["id"]
    jpg = PHOTOS_DIR / f"{pid}.jpg"
    svg = PHOTOS_DIR / f"{pid}.svg"
    if is_usable_jpg(jpg):
        player["photo"] = f"/assets/players/photos/{pid}.jpg"
        player["photoOk"] = True
        if not player.get("photoSource"):
            player["photoSource"] = "cached"
        return
    source = fetch_thumb(player["wikipediaTitle"], "en")
    time.sleep(0.35)
    if not source:
        source = fetch_thumb(player["wikipediaTitle"], "pt")
        time.sleep(0.35)
    if source and download(source, jpg):
        player["photo"] = f"/assets/players/photos/{pid}.jpg"
        player["photoSource"] = source
        player["photoOk"] = True
        if svg.exists():
            svg.unlink()
        time.sleep(0.2)
        return
    write_placeholder(svg, player["name"])
    player["photo"] = f"/assets/players/photos/{pid}.svg"
    player["photoSource"] = source
    player["photoOk"] = False


def make_player(
    name: str,
    wiki: str,
    position: str,
    nationality: str,
    goals: int,
    appearances: int,
    clean_sheets: int | None,
    birth_year: int | None,
    teams: list[str],
) -> dict:
    key = slugify(name)
    return {
        "id": key,
        "name": name,
        "wikipediaTitle": wiki,
        "position": position,
        "nationality": nationality,
        "goals": goals,
        "appearances": appearances,
        "cleanSheets": clean_sheets if position == "GK" else None,
        "birthYear": birth_year,
        "nationalTeams": teams,
        "photo": f"/assets/players/photos/{key}.jpg",
        "photoSource": None,
        "photoOk": False,
    }


def main() -> None:
    PHOTOS_DIR.mkdir(parents=True, exist_ok=True)
    data = json.loads(META_PATH.read_text(encoding="utf-8"))
    players: list[dict] = data["players"]
    by_id = {p["id"]: p for p in players}
    by_wiki = {p["wikipediaTitle"].lower(): p for p in players}

    # Tag existing capped-style entries with nationalTeams from nationality.
    for player in players:
        teams = player.get("nationalTeams")
        if not isinstance(teams, list) or not teams:
            player["nationalTeams"] = [player["nationality"]]

    added: list[str] = []
    updated = 0
    for row in BRAZIL_SELECAO:
        name, wiki, pos, nat, goals, apps, cs, birth, teams = row
        key = slugify(name)
        existing = by_id.get(key) or by_wiki.get(wiki.lower())
        if existing:
            existing["nationalTeams"] = teams
            if existing.get("birthYear") is None and birth is not None:
                existing["birthYear"] = birth
            # Prefer Brazil nationality for seleção stars
            if nat == "Brazil":
                existing["nationality"] = "Brazil"
            updated += 1
            continue
        player = make_player(name, wiki, pos, nat, goals, apps, cs, birth, teams)
        players.append(player)
        by_id[player["id"]] = player
        added.append(player["name"])

    # Drop weak entries to stay near TARGET
    if len(players) > TARGET:
        droppable = [p for p in players if p["id"] in DROP_IDS and "Brazil" not in (p.get("nationalTeams") or [])]
        # Prefer dropping photoOk false first among droppable, then any droppable
        droppable.sort(key=lambda p: (p.get("photoOk") is True, p["appearances"]))
        remove_ids = {p["id"] for p in droppable[: max(0, len(players) - TARGET)]}
        # If still over, drop more non-Brazil photoOk false with low appearances
        if len(players) - len(remove_ids) > TARGET:
            extras = [
                p
                for p in players
                if p["id"] not in remove_ids
                and "Brazil" not in (p.get("nationalTeams") or [])
                and p.get("nationality") != "Brazil"
                and not p.get("photoOk")
            ]
            extras.sort(key=lambda p: p.get("appearances") or 0)
            for p in extras:
                if len(players) - len(remove_ids) <= TARGET:
                    break
                remove_ids.add(p["id"])
        before = len(players)
        players = [p for p in players if p["id"] not in remove_ids]
        print(f"Removed {before - len(players)} weaker entries; now {len(players)}")

    # Photos for newly added (and any Brazil still missing jpg)
    need_photo = [
        p
        for p in players
        if p["name"] in added or (p.get("nationality") == "Brazil" and not p.get("photoOk"))
    ]
    print(f"Fetching photos for {len(need_photo)} players…")
    for i, player in enumerate(need_photo, start=1):
        ensure_photo(player)
        if i % 15 == 0:
            print(f"  photos {i}/{len(need_photo)}")

    brazil = [
        p
        for p in players
        if p.get("nationality") == "Brazil" or "Brazil" in (p.get("nationalTeams") or [])
    ]
    photo_ok = sum(1 for p in players if p.get("photoOk"))
    fields = data.get("fields") or {}
    fields["nationalTeams"] = (
        "Senior national teams the player represented (e.g. [\"Brazil\"]); gameplay still uses nationality"
    )
    data["fields"] = fields
    data["count"] = len(players)
    data["version"] = max(int(data.get("version") or 1), 2)
    data["players"] = players
    META_PATH.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    print(f"Updated existing tags: {updated}")
    print(f"Newly added: {len(added)}")
    print(f"Brazil national-team players: {len(brazil)}")
    print(f"Total players: {len(players)}; photoOk={photo_ok}")
    print("Sample new Brazilians:", ", ".join(added[:15]) if added else "(none — all already present)")


if __name__ == "__main__":
    main()
