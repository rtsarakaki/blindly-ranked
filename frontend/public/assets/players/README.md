# Player assets

`players.json` holds the famous-players pool used by Blindly Ranked.

## Fields

| Field | Meaning |
| --- | --- |
| `goals` | Approximate career goals (club + international when commonly cited) |
| `appearances` | Approximate career matches played |
| `cleanSheets` | Goalkeepers only: approximate matches without conceding |
| `photo` | Local path under `/assets/players/photos/` |
| `photoOk` | `true` when a real JPG exists (not an SVG placeholder) |

## Photos

- JPGs are downloaded from Wikipedia page thumbnails when available.
- Missing photos fall back to a generated SVG placeholder.
- Matchmaking prefers `photoOk: true` players.

## Regenerate

```bash
python3 scripts/generate_players_dataset.py
# Multi-source fill for missing photos:
python3 scripts/fill_missing_media.py --only=players
```
