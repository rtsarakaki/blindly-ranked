#!/usr/bin/env python3
"""Update football player career goals (and appearances) in players.json.

Definition of "gols oficiais" used by Blindly Ranked:
  senior club goals in all competitions listed on Wikipedia career tables
  + senior national-team goals (FIFA/association A-team).

Primary source: English Wikipedia career statistics tables.
Curated overrides cover pages that do not parse cleanly (Pelé, etc.).

Usage:
  python3 scripts/update_player_goals.py            # dry-run
  python3 scripts/update_player_goals.py --apply    # write players.json + README note
  python3 scripts/update_player_goals.py --apply --limit=80
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
META_PATH = ROOT / "frontend" / "public" / "assets" / "players" / "players.json"
README_PATH = ROOT / "frontend" / "public" / "assets" / "players" / "README.md"
UA = "BlindlyRankedBot/1.4 (educational; career goals alignment)"
NUM_RE = re.compile(r">(\d{1,3}(?:,\d{3})*|\d+)</t[dh]>", re.I)

# Manual overrides: player id -> (goals, appearances|None to keep, source note)
# Prefer Wikipedia club Career total + senior NT when known.
CURATED: dict[str, tuple[int, int | None, str]] = {
    # Guinness/FIFA-style all-matches total remains the public figure for Pelé.
    "pele": (
        1283,
        1363,
        "Guinness/FIFA-style career total incl. friendlies/tours (canonical public figure)",
    ),
    "romario": (745, 963, "Wikipedia club Career total 690 + Brazil 55"),
    "didier-drogba": (368, 794, "Wikipedia club Career total 303 + Ivory Coast 65"),
    "jose-altafini": (
        316,
        None,
        "Keep approximate; dual nationality career totals vary by source",
    ),
    # Wikipedia page mixes competition-split tables; CBF/Wikipedia year table is 56/7.
    "leonardo-araujo": (
        114,
        617,
        "Wikipedia club Career total 107 + Brazil 7 (56 caps)",
    ),
    # Popular / older tallies (~232) exceed the sparse Wikipedia career table (~114).
    "garrincha": (
        232,
        600,
        "Commonly cited career total; Wikipedia club table undercounts vs Brazilian sources",
    ),
}


@dataclass
class WikiTotals:
    club_apps: int
    club_goals: int
    nt_apps: int | None
    nt_goals: int | None

    @property
    def goals(self) -> int | None:
        if self.nt_goals is None:
            return None
        return self.club_goals + self.nt_goals

    @property
    def appearances(self) -> int | None:
        if self.nt_apps is None:
            return None
        return self.club_apps + self.nt_apps


def cells_from(fragment: str) -> list[int]:
    return [int(m.group(1).replace(",", "")) for m in NUM_RE.finditer(fragment)]


def fetch_wikipedia_html(title: str) -> str:
    url = "https://en.wikipedia.org/wiki/" + urllib.parse.quote(
        title.replace(" ", "_")
    )
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=45) as resp:
        return resp.read().decode("utf-8", "replace")


def extract_club_career(html: str) -> tuple[int, int] | None:
    best: tuple[int, int] | None = None
    for match in re.finditer(r"Career total</t[hd]>(.*?)</tr>", html, re.I | re.S):
        cells = cells_from(match.group(1))
        if len(cells) < 2:
            continue
        apps, goals = cells[-2], cells[-1]
        # Guard against tiny youth / reserve subtotals mistaken as career.
        if apps < 20:
            continue
        if best is None or apps > best[0]:
            best = (apps, goals)
    return best


def extract_nt_career(html: str) -> tuple[int, int] | None:
    markers = (
        "appearances and goals by national team and year",
        "appearances and goals by national team",
        "national team and year",
        "international goals by competition",
    )
    chunk = ""
    lower = html.lower()
    for marker in markers:
        idx = lower.find(marker)
        if idx >= 0:
            chunk = html[idx : idx + 80000]
            break
    if not chunk:
        # Some pages only expose a competition-split international table.
        idx = lower.rfind('id="international"')
        if idx >= 0:
            chunk = html[idx : idx + 50000]
    if not chunk:
        return None

    two_cell: list[tuple[int, int]] = []
    multi_cell: list[tuple[int, int]] = []
    for match in re.finditer(
        r"<tr[^>]*>\s*<t[hd][^>]*>Total</t[hd]>(.*?)</tr>",
        chunk,
        re.I | re.S,
    ):
        cells = cells_from(match.group(1))
        if len(cells) < 2:
            continue
        apps, goals = cells[-2], cells[-1]
        if not (5 <= apps <= 250 and 0 <= goals <= 200):
            continue
        # Prefer plain year-by-year totals (exactly apps+goals). Competition-split
        # tables can expose larger misleading "Total" rows (e.g. Leonardo Araújo).
        if len(cells) == 2:
            two_cell.append((apps, goals))
        else:
            multi_cell.append((apps, goals))
    pool = two_cell or multi_cell
    if not pool:
        return None
    return max(pool, key=lambda item: (item[0], item[1]))


def parse_wikipedia_totals(html: str) -> WikiTotals | None:
    club = extract_club_career(html)
    if club is None:
        return None
    nt = extract_nt_career(html)
    return WikiTotals(club[0], club[1], nt[0] if nt else None, nt[1] if nt else None)


def load_meta() -> dict:
    with META_PATH.open(encoding="utf-8") as fh:
        return json.load(fh)


def save_meta(meta: dict) -> None:
    META_PATH.write_text(
        json.dumps(meta, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )


def update_readme(as_of: str, updated_count: int) -> None:
    text = README_PATH.read_text(encoding="utf-8")
    goals_block = f"""| `goals` | Official career goals: senior club (all competitions on Wikipedia career tables) + senior national team. Aligned to public databases (primarily English Wikipedia / cross-checked with Transfermarkt-style club+NT totals) as of {as_of}. Example: Sadio Mané = 260 club + 56 Senegal = 316 ([Wikipedia](https://en.wikipedia.org/wiki/Sadio_Man%C3%A9), [Transfermarkt](https://www.transfermarkt.com/sadio-mane/profil/spieler/200512)). Historical exceptions (e.g. Pelé) may keep the widely cited Guinness-style total that includes friendlies/tours. Maintained via `scripts/update_player_goals.py` (this run changed {updated_count} players). |"""
    if "| `goals` |" in text:
        text = re.sub(r"\| `goals` \|.*?\|", goals_block, text, count=1, flags=re.S)
    else:
        text += "\n" + goals_block + "\n"

    note = f"""
## Goals definition (gols oficiais)

- **Default:** club goals in official competitions (league, domestic cups, continental, etc. as listed in Wikipedia “Career total”) **plus** senior national-team goals.
- **Not included by default:** youth/olympic-only caps, and pure club friendlies — except where a legend’s public figure is the Guinness/FIFA all-matches total (Pelé).
- **Sources:** English Wikipedia career statistics; Transfermarkt for cross-checks. Figures snapshotted **{as_of}** (active players will drift).
- **Maintenance:** `python3 scripts/update_player_goals.py --apply`
"""
    if "## Goals definition" in text:
        text = re.sub(
            r"## Goals definition \(gols oficiais\).*?(?=\n## |\Z)",
            note.strip() + "\n\n",
            text,
            count=1,
            flags=re.S,
        )
    else:
        # Insert after Fields table / before Photos
        if "## Photos" in text:
            text = text.replace("## Photos", note.strip() + "\n\n## Photos", 1)
        else:
            text = text.rstrip() + "\n\n" + note

    README_PATH.write_text(text, encoding="utf-8")


def prioritize(players: list[dict]) -> list[dict]:
    def score(player: dict) -> tuple:
        pid = player.get("id", "")
        pos = player.get("position") or ""
        goals = player.get("goals") or 0
        brazil = 0 if (
            player.get("nationality") == "Brazil"
            or "Brazil" in (player.get("nationalTeams") or [])
        ) else 1
        # Round placeholder-ish totals first among attackers
        placeholder = 0 if goals in {80, 100, 120, 150, 200, 250, 300, 350, 400} else 1
        pos_rank = 0 if pos == "FW" else 1 if pos == "MF" else 2
        curated = 0 if pid in CURATED else 1
        return (curated, brazil, placeholder, pos_rank, -goals, pid)

    return sorted(players, key=score)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--apply", action="store_true", help="Write players.json")
    parser.add_argument("--limit", type=int, default=0, help="Max Wikipedia fetches (0=all)")
    parser.add_argument("--sleep", type=float, default=0.35, help="Delay between fetches")
    parser.add_argument(
        "--ids",
        type=str,
        default="",
        help="Comma-separated player ids to update only",
    )
    args = parser.parse_args()

    meta = load_meta()
    players: list[dict] = meta["players"]
    by_id = {p["id"]: p for p in players}
    id_filter = {x.strip() for x in args.ids.split(",") if x.strip()}

    targets = prioritize(players)
    if id_filter:
        targets = [p for p in targets if p["id"] in id_filter]

    changes: list[tuple[str, int, int, int | None, int | None, str]] = []
    fetch_count = 0
    failures: list[str] = []

    # 1) Curated overrides first
    for pid, (goals, apps, note) in CURATED.items():
        if id_filter and pid not in id_filter:
            continue
        player = by_id.get(pid)
        if not player:
            continue
        old_g = int(player.get("goals") or 0)
        old_a = player.get("appearances")
        new_a = apps if apps is not None else old_a
        if old_g != goals or (apps is not None and old_a != apps):
            changes.append((pid, old_g, goals, old_a, new_a, f"curated: {note}"))
            if args.apply:
                player["goals"] = goals
                if apps is not None:
                    player["appearances"] = apps

    # 2) Wikipedia for remaining players with titles
    for player in targets:
        pid = player["id"]
        if pid in CURATED:
            continue
        title = player.get("wikipediaTitle")
        if not title:
            continue
        if args.limit and fetch_count >= args.limit:
            break
        fetch_count += 1
        try:
            html = fetch_wikipedia_html(title)
            totals = parse_wikipedia_totals(html)
        except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError) as exc:
            failures.append(f"{pid}: fetch error {exc}")
            time.sleep(args.sleep)
            continue
        except Exception as exc:  # noqa: BLE001 — keep batch running
            failures.append(f"{pid}: parse error {exc}")
            time.sleep(args.sleep)
            continue

        time.sleep(args.sleep)
        if totals is None or totals.goals is None:
            failures.append(f"{pid}: incomplete wiki totals (need club+NT)")
            continue

        old_g = int(player.get("goals") or 0)
        old_a = player.get("appearances")
        new_g = totals.goals
        new_a = totals.appearances
        # Sanity: skip absurd regressions for goalkeepers / defenders with tiny totals
        if player.get("position") == "GK" and new_g > 50:
            failures.append(f"{pid}: skipped suspicious GK goals {new_g}")
            continue
        if abs(new_g - old_g) == 0 and (new_a is None or new_a == old_a):
            continue

        note = (
            f"wikipedia {title}: club {totals.club_goals}+NT {totals.nt_goals}"
            f" (apps {totals.club_apps}+{totals.nt_apps})"
        )
        changes.append((pid, old_g, new_g, old_a, new_a, note))
        if args.apply:
            player["goals"] = new_g
            if new_a is not None:
                player["appearances"] = new_a

    # Report
    print(f"Fetched Wikipedia pages: {fetch_count}")
    print(f"Players with goal updates: {len(changes)}")
    for pid, old_g, new_g, old_a, new_a, note in changes[:80]:
        apps_bit = ""
        if new_a is not None and new_a != old_a:
            apps_bit = f", apps {old_a}->{new_a}"
        print(f"  {pid}: goals {old_g}->{new_g}{apps_bit}  [{note}]")
    if len(changes) > 80:
        print(f"  ... +{len(changes) - 80} more")
    if failures:
        print(f"Incomplete/failed ({len(failures)}):")
        for line in failures[:40]:
            print(f"  - {line}")
        if len(failures) > 40:
            print(f"  ... +{len(failures) - 40} more")

    if args.apply:
        meta["count"] = len(players)
        # Keep fields docs in sync if present
        fields = meta.get("fields")
        if isinstance(fields, dict) and "goals" in fields:
            fields["goals"] = (
                "Official career goals: senior club (all competitions) "
                "+ senior national team; see assets README"
            )
        save_meta(meta)
        update_readme(date.today().isoformat(), len(changes))
        print(f"Wrote {META_PATH}")
        print(f"Updated {README_PATH}")
    else:
        print("Dry-run only. Re-run with --apply to write files.")

    return 0


if __name__ == "__main__":
    sys.exit(main())
