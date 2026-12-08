#!/usr/bin/env python3
"""Patch films.json display titles to Brazilian Portuguese without touching ids/photos."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from asset_utils import write_dataset  # noqa: E402
from film_pt_titles import FILM_PT_TITLES, pt_title  # noqa: E402

META_PATH = ROOT / "frontend" / "public" / "assets" / "films" / "films.json"


def main() -> None:
    data = json.loads(META_PATH.read_text(encoding="utf-8"))
    films = data["films"]
    updated = 0
    unchanged = 0
    missing: list[str] = []
    examples: list[tuple[str, str, str]] = []

    for film in films:
        original = film.get("originalTitle") or film.get("title") or film.get("name")
        if not isinstance(original, str):
            continue
        # If already patched, prefer stored originalTitle
        if "originalTitle" in film and isinstance(film["originalTitle"], str):
            original = film["originalTitle"]
        elif original not in FILM_PT_TITLES and film.get("title") in FILM_PT_TITLES:
            # title still English
            original = film["title"]
        elif original not in FILM_PT_TITLES:
            # Try matching current English title fields
            for key in ("title", "name"):
                candidate = film.get(key)
                if isinstance(candidate, str) and candidate in FILM_PT_TITLES:
                    original = candidate
                    break

        year = film.get("releaseYear")
        display = pt_title(original, year if isinstance(year, int) else None)
        if original not in FILM_PT_TITLES:
            missing.append(f"{film.get('id')}: {original}")

        before = film.get("title")
        film["originalTitle"] = original
        film["title"] = display
        film["name"] = display
        if before != display:
            updated += 1
            if len(examples) < 12:
                examples.append((film["id"], str(before), display))
        else:
            unchanged += 1

    fields = data.setdefault("fields", {})
    fields["title"] = "Brazilian Portuguese display title"
    fields["originalTitle"] = "English original title (id source)"
    data["count"] = len(films)
    write_dataset(META_PATH, data)

    print(f"films={len(films)} updated={updated} unchanged={unchanged}")
    if missing:
        print(f"missing_map={len(missing)}")
        for row in missing[:20]:
            print(f"  ! {row}")
    print("examples:")
    for item_id, before, after in examples:
        print(f"  {item_id}: {before!r} → {after!r}")


if __name__ == "__main__":
    main()
