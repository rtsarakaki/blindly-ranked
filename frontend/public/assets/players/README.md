# Player assets

`players.json` holds the famous-players pool used by Blindly Ranked.

## Fields

| Field | Meaning |
| --- | --- |
| `goals` | Official career goals: senior club (all competitions on Wikipedia career tables) + senior national team. Aligned to public databases (primarily English Wikipedia / cross-checked with Transfermarkt-style club+NT totals) as of 2026-12-07. Example: Sadio Mané = 260 club + 56 Senegal = 316 ([Wikipedia](https://en.wikipedia.org/wiki/Sadio_Man%C3%A9), [Transfermarkt](https://www.transfermarkt.com/sadio-mane/profil/spieler/200512)). Historical exceptions (e.g. Pelé) may keep the widely cited Guinness-style total that includes friendlies/tours. Bulk update via `scripts/update_player_goals.py` corrected **428** players. |
| `appearances` | Career matches on the same club+NT basis when Wikipedia totals were available; otherwise left as prior approximate values |
| `cleanSheets` | Goalkeepers only: approximate matches without conceding |
| `nationalTeams` | Senior national teams represented (e.g. `["Brazil"]`) |
| `photo` | Local path under `/assets/players/photos/` |
| `photoOk` | `true` when a real JPG exists (not an SVG placeholder) |

## Goals definition (gols oficiais)

- **Default:** club goals in official competitions (league, domestic cups, continental, etc. as listed in Wikipedia “Career total”) **plus** senior national-team goals.
- **Not included by default:** youth/olympic-only caps, and pure club friendlies — except where a legend’s public figure is the Guinness/FIFA all-matches total (Pelé).
- **Sources:** English Wikipedia career statistics; Transfermarkt for cross-checks. Figures snapshotted **2026-12-07** (active players will drift).
- **Maintenance:** `python3 scripts/update_player_goals.py --apply`


## Photos

- JPGs are downloaded from Wikipedia page thumbnails when available.
- Missing photos fall back to a generated SVG placeholder.
- Matchmaking prefers `photoOk: true` players.
- Catalog emphasizes national-team (seleção) players, especially Brazil.

## Regenerate

```bash
python3 scripts/generate_players_dataset.py
# Strengthen Brazilian / national-team coverage:
python3 scripts/enrich_selecao_players.py
# Align career goals/apps to Wikipedia club+NT totals:
python3 scripts/update_player_goals.py --apply
# Multi-source fill for missing photos:
python3 scripts/fill_missing_media.py --only=players
```
