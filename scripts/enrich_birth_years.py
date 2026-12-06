#!/usr/bin/env python3
"""Enrich players.json with birthYear from Wikipedia/Wikidata (P569)."""

from __future__ import annotations

import json
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
META_PATH = ROOT / "frontend" / "public" / "assets" / "players" / "players.json"
USER_AGENT = "BlindlyRankedBot/1.0 (educational; birth-year enrich)"
BATCH = 20


def wiki_to_qid(batch_titles: list[str]) -> tuple[dict[str, str], dict[str, str], dict[str, str]]:
    params = {
        "action": "query",
        "prop": "pageprops",
        "ppprop": "wikibase_item",
        "titles": "|".join(batch_titles),
        "format": "json",
        "redirects": "1",
    }
    url = "https://en.wikipedia.org/w/api.php?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=40) as resp:
        payload = json.loads(resp.read().decode("utf-8"))
    query = payload.get("query") or {}
    pages = query.get("pages") or {}
    redirects = {r["from"]: r["to"] for r in query.get("redirects") or []}
    normalized = {n["from"]: n["to"] for n in query.get("normalized") or []}
    title_to_qid: dict[str, str] = {}
    for page in pages.values():
        title = page.get("title")
        qid = (page.get("pageprops") or {}).get("wikibase_item")
        if title and qid:
            title_to_qid[title] = qid
    return title_to_qid, redirects, normalized


def resolve_title(title: str, normalized: dict[str, str], redirects: dict[str, str]) -> str:
    resolved = normalized.get(title, title)
    return redirects.get(resolved, resolved)


def birth_from_entity(entity: dict | None) -> int | None:
    claims = (entity or {}).get("claims") or {}
    p569 = claims.get("P569") or []
    if not p569:
        return None
    try:
        raw = p569[0]["mainsnak"]["datavalue"]["value"]["time"]
        year = int(raw[1:5])
        if 1850 <= year <= 2015:
            return year
    except (KeyError, TypeError, ValueError, IndexError):
        return None
    return None


def lookup_qid(
    wikipedia_title: str,
    title_to_qid: dict[str, str],
    redirects: dict[str, str],
    normalized: dict[str, str],
) -> str | None:
    candidates = [wikipedia_title.replace("_", " "), wikipedia_title]
    for candidate in candidates:
        resolved = resolve_title(candidate, normalized, redirects)
        qid = title_to_qid.get(resolved) or title_to_qid.get(candidate)
        if qid:
            return qid
    needle = wikipedia_title.lower()
    for title, qid in title_to_qid.items():
        if title.replace(" ", "_").lower() == needle:
            return qid
        if title.lower() == wikipedia_title.replace("_", " ").lower():
            return qid
    return None


def main() -> None:
    data = json.loads(META_PATH.read_text(encoding="utf-8"))
    players = data["players"]
    for player in players:
        if "birthYear" not in player:
            player["birthYear"] = None

    need = [player for player in players if not isinstance(player.get("birthYear"), int)]
    print(f"Need birthYear for {len(need)} players")

    found = 0
    missing = 0
    errors = 0

    for index in range(0, len(need), BATCH):
        batch = need[index : index + BATCH]
        titles = [player["wikipediaTitle"] for player in batch]
        try:
            title_to_qid, redirects, normalized = wiki_to_qid(titles)
            time.sleep(1.0)
            qids = list({qid for qid in title_to_qid.values()})
            if not qids:
                missing += len(batch)
                continue
            params = {
                "action": "wbgetentities",
                "ids": "|".join(qids),
                "props": "claims",
                "format": "json",
            }
            url = "https://www.wikidata.org/w/api.php?" + urllib.parse.urlencode(params)
            req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
            with urllib.request.urlopen(req, timeout=40) as resp:
                entities = json.loads(resp.read().decode("utf-8")).get("entities") or {}
            time.sleep(1.0)
            for player in batch:
                qid = lookup_qid(
                    player["wikipediaTitle"],
                    title_to_qid,
                    redirects,
                    normalized,
                )
                year = birth_from_entity(entities.get(qid)) if qid else None
                if year is None:
                    missing += 1
                else:
                    player["birthYear"] = year
                    found += 1
            if (index // BATCH) % 5 == 0:
                META_PATH.write_text(
                    json.dumps(data, ensure_ascii=False, indent=2) + "\n",
                    encoding="utf-8",
                )
            print(
                f"progress {min(index + BATCH, len(need))}/{len(need)} "
                f"found={found} missing={missing}"
            )
        except (urllib.error.HTTPError, urllib.error.URLError, TimeoutError) as exc:
            errors += 1
            print(f"ERR batch {index}: {exc}")
            time.sleep(8)

    if "fields" in data and isinstance(data["fields"], dict):
        data["fields"]["birthYear"] = (
            "Approximate year of birth when known; null excluded from birthYear rankings"
        )

    META_PATH.write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    have = sum(1 for player in players if isinstance(player.get("birthYear"), int))
    print(f"Wrote {META_PATH}: birthYear set for {have}/{len(players)} (errors={errors})")


if __name__ == "__main__":
    main()
