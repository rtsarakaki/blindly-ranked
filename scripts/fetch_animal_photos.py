#!/usr/bin/env python3
"""Download a Wikipedia lead photo for each animal in the field guide."""

from __future__ import annotations

import json
import re
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

from asset_utils import USER_AGENT, download_photo, is_usable_jpg

ROOT = Path(__file__).resolve().parents[1]
PHOTOS = ROOT / "frontend" / "public" / "assets" / "animals" / "photos"
SOURCES = ROOT / "frontend" / "lib" / "animal-photo-sources.json"

# Portuguese display name, English titles, optional Commons file that replaces a bad lead image.
TITLES: list[tuple[str, list[str]] | tuple[str, list[str], str]] = [
    ("Elefante-africano", ["African bush elephant"]),
    ("Elefante-asiático", ["Asian elephant"]),
    ("Baleia-azul", ["Blue whale"]),
    ("Baleia-jubarte", ["Humpback whale"]),
    ("Orca", ["Orca"]),
    ("Cachalote", ["Sperm whale"]),
    ("Golfinho-nariz-de-garrafa", ["Common bottlenose dolphin"]),
    ("Tubarão-baleia", ["Whale shark"]),
    ("Leão", ["Lion"]),
    ("Tigre", ["Tiger"]),
    ("Guepardo", ["Cheetah"]),
    ("Leopardo", ["Leopard"]),
    ("Onça-pintada", ["Jaguar"]),
    ("Puma", ["Cougar"]),
    ("Lobo-cinzento", ["Wolf"]),
    ("Raposa-vermelha", ["Red fox"]),
    ("Hiena-malhada", ["Spotted hyena"]),
    ("Urso-polar", ["Polar bear"]),
    ("Urso-pardo", ["Brown bear"]),
    ("Panda-gigante", ["Giant panda"]),
    ("Gorila", ["Gorilla"]),
    ("Chimpanzé", ["Chimpanzee"]),
    ("Orangotango", ["Orangutan"]),
    ("Girafa", ["Giraffe"]),
    ("Hipopótamo", ["Hippopotamus"]),
    ("Rinoceronte-branco", ["White rhinoceros"]),
    ("Rinoceronte-negro", ["Black rhinoceros"]),
    ("Zebra", ["Plains zebra"]),
    ("Cavalo", ["Horse"]),
    ("Camelo", ["Bactrian camel"]),
    ("Dromedário", ["Dromedary"]),
    ("Búfalo-africano", ["African buffalo"]),
    ("Bisão-americano", ["American bison"]),
    ("Alce", ["Moose"]),
    ("Canguru-vermelho", ["Red kangaroo"]),
    ("Coala", ["Koala"]),
    ("Capivara", ["Capybara"]),
    ("Anta-brasileira", ["South American tapir"]),
    ("Tamanduá-bandeira", ["Giant anteater"]),
    ("Preguiça-de-três-dedos", ["Brown-throated sloth", "Three-toed sloth"]),
    ("Avestruz", ["Common ostrich"]),
    ("Ema", ["Greater rhea"]),
    ("Pinguim-imperador", ["Emperor penguin"]),
    ("Albatroz-errante", ["Wandering albatross"]),
    ("Águia-real", ["Golden eagle"]),
    ("Falcão-peregrino", ["Peregrine falcon"]),
    ("Condor-dos-Andes", ["Andean condor"]),
    ("Harpia", ["Harpy eagle"]),
    ("Coruja-das-neves", ["Snowy owl"], "File:Bubo scandiacus (Linnaeus, 1758) Male.jpg"),
    ("Arara-azul-grande", ["Hyacinth macaw"]),
    ("Tucano-toco", ["Toco toucan"]),
    ("Flamingo", ["Greater flamingo"]),
    ("Pelicano-branco", ["Great white pelican"]),
    ("Cisne-branco", ["Mute swan"]),
    ("Pavão", ["Indian peafowl"]),
    ("Papagaio-cinzento", ["African grey parrot"]),
    ("Beija-flor", ["Ruby-throated hummingbird"], "File:Archilochus colubris -flying -male-8.jpg"),
    ("Pato-real", ["Mallard"]),
    ("Corvo", ["Common raven"]),
    ("Gaivota-prateada", ["European herring gull"]),
    ("Crocodilo-de-água-salgada", ["Saltwater crocodile"]),
    ("Crocodilo-do-Nilo", ["Nile crocodile"]),
    ("Jacaré-açu", ["Black caiman"]),
    ("Dragão-de-Komodo", ["Komodo dragon"]),
    ("Iguana-verde", ["Green iguana"]),
    ("Jiboia", ["Boa constrictor"]),
    ("Sucuri-verde", ["Green anaconda"]),
    ("Píton-reticulada", ["Reticulated python"]),
    ("Naja-real", ["King cobra"]),
    ("Cascavel", ["Crotalus durissus", "South American rattlesnake"]),
    ("Tartaruga-de-couro", ["Leatherback sea turtle"]),
    ("Tartaruga-verde", ["Green sea turtle"]),
    ("Tartaruga-gigante-de-Galápagos", ["Galápagos tortoise", "Galapagos tortoise"]),
    ("Jabuti-piranga", ["Chelonoidis carbonarius", "Red-footed tortoise"]),
    ("Camaleão-pantera", ["Panther chameleon"]),
    ("Lagartixa-leopardo", ["Leopard gecko"]),
    ("Axolote", ["Axolotl"]),
    ("Salamandra-gigante-chinesa", ["Chinese giant salamander"]),
    ("Sapo-cururu", ["Cane toad"]),
    ("Rã-touro-americana", ["American bullfrog"]),
    ("Tubarão-branco", ["Great white shark"]),
    ("Tubarão-martelo", ["Hammerhead shark", "Great hammerhead"]),
    ("Tubarão-tigre", ["Tiger shark"]),
    ("Tubarão-da-Groenlândia", ["Greenland shark"]),
    ("Peixe-espada", ["Swordfish"]),
    ("Marlim-azul", ["Atlantic blue marlin"]),
    ("Atum-rabilho", ["Atlantic bluefin tuna"]),
    ("Peixe-lua", ["Ocean sunfish"]),
    ("Arraia-manta", ["Giant oceanic manta ray", "Oceanic manta ray"]),
    ("Peixe-serra", ["Sawfish"]),
    ("Pirarucu", ["Arapaima"]),
    ("Piranha-vermelha", ["Red-bellied piranha"]),
    ("Peixe-palhaço", ["Ocellaris clownfish"]),
    ("Cavalo-marinho", ["Seahorse"]),
    ("Polvo-gigante-do-Pacífico", ["Giant Pacific octopus"]),
    ("Lula-gigante", ["Giant squid"]),
    ("Água-viva-juba-de-leão", ["Lion's mane jellyfish"]),
    ("Caranguejo-aranha-japonês", ["Japanese spider crab"]),
    ("Lagosta-americana", ["American lobster"]),
    ("Estrela-do-mar-girassol", ["Sunflower sea star"]),
]

BAD_NAME = re.compile(
    r"map|range|distrib|locator|diagram|skeleton|skull|icon|logo|flag|"
    r"chart|cladogram|phylogen|stamp|coin|emblem|wordmark|coat.of.arms|"
    r"locator|blank|question|commons-logo|wiki",
    re.I,
)


def slugify(name: str) -> str:
    folded = unicodedata.normalize("NFD", name)
    folded = "".join(ch for ch in folded if unicodedata.category(ch) != "Mn")
    folded = folded.lower()
    folded = re.sub(r"[^a-z0-9]+", "-", folded).strip("-")
    return folded


def commons_file_thumb(file_title: str) -> str | None:
    params = {
        "action": "query",
        "format": "json",
        "titles": file_title,
        "prop": "imageinfo",
        "iiprop": "url",
        "iiurlwidth": "800",
    }
    url = "https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(
        url,
        headers={"User-Agent": USER_AGENT, "Accept": "application/json"},
    )
    try:
        with urllib.request.urlopen(req, timeout=25) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
    except Exception as exc:  # noqa: BLE001
        print(f"  commons error {file_title}: {exc}")
        return None
    pages = ((payload.get("query") or {}).get("pages")) or {}
    for page in pages.values():
        info = (page.get("imageinfo") or [None])[0] or {}
        source = info.get("thumburl") or info.get("url")
        if isinstance(source, str) and source:
            return source.split("?")[0]
    return None


def page_thumb(title: str) -> str | None:
    params = {
        "action": "query",
        "format": "json",
        "prop": "pageimages",
        "piprop": "thumbnail|name",
        "pithumbsize": "800",
        "titles": title,
        "redirects": "1",
    }
    url = "https://en.wikipedia.org/w/api.php?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(
        url,
        headers={"User-Agent": USER_AGENT, "Accept": "application/json"},
    )
    payload = None
    for attempt in range(6):
        try:
            with urllib.request.urlopen(req, timeout=25) as resp:
                payload = json.loads(resp.read().decode("utf-8"))
            break
        except urllib.error.HTTPError as exc:
            if exc.code == 429 and attempt < 5:
                wait = 12 * (attempt + 1)
                print(f"  429 {title} — sleeping {wait}s")
                time.sleep(wait)
                continue
            print(f"  api error {title}: {exc}")
            return None
        except Exception as exc:  # noqa: BLE001 — log and try the next title
            print(f"  api error {title}: {exc}")
            return None
    if not isinstance(payload, dict):
        return None
    pages = ((payload.get("query") or {}).get("pages")) or {}
    for page in pages.values():
        if page.get("missing") is not None:
            continue
        thumb = (page or {}).get("thumbnail") or {}
        source = thumb.get("source")
        name = str(page.get("pageimage") or source or "")
        if not isinstance(source, str) or not source:
            continue
        if name.lower().endswith(".svg") or source.lower().endswith(".svg"):
            continue
        if BAD_NAME.search(name):
            continue
        return source.split("?")[0]
    return None


def main() -> None:
    PHOTOS.mkdir(parents=True, exist_ok=True)
    sources: dict[str, dict[str, str]] = {}
    if SOURCES.exists():
        sources = json.loads(SOURCES.read_text(encoding="utf-8"))
    failed: list[str] = []
    for index, row in enumerate(TITLES, start=1):
        name = row[0]
        titles = row[1]
        preferred = row[2] if len(row) > 2 else None
        item_id = slugify(name)
        dest = PHOTOS / f"{item_id}.jpg"
        if (
            is_usable_jpg(dest)
            and item_id in sources
            and (preferred is None or sources[item_id].get("file") == preferred)
        ):
            print(f"{index:03d} cached {item_id}")
            continue
        saved = False
        if preferred:
            source = commons_file_thumb(preferred)
            time.sleep(0.85)
            if source and download_photo(source, dest) and is_usable_jpg(dest):
                sources[item_id] = {
                    "wikipediaTitle": titles[0],
                    "photoSource": source,
                    "file": preferred,
                }
                print(f"{index:03d} ok {item_id} <- {preferred}")
                saved = True
        if saved:
            continue
        for title in titles:
            source = page_thumb(title)
            time.sleep(0.85)
            if not source:
                continue
            if download_photo(source, dest) and is_usable_jpg(dest):
                sources[item_id] = {
                    "wikipediaTitle": title,
                    "photoSource": source,
                }
                print(f"{index:03d} ok {item_id} <- {title}")
                saved = True
                time.sleep(0.15)
                break
            print(f"  miss {item_id} / {title}")
        if not saved:
            failed.append(f"{item_id} ({', '.join(titles)})")
            print(f"{index:03d} FAIL {item_id}")
        if index % 20 == 0:
            SOURCES.write_text(
                json.dumps(sources, ensure_ascii=False, indent=2) + "\n",
                encoding="utf-8",
            )
    SOURCES.write_text(
        json.dumps(sources, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"saved {len(sources)} / {len(TITLES)}")
    if failed:
        print("FAILED:")
        for line in failed:
            print(" -", line)


if __name__ == "__main__":
    main()
