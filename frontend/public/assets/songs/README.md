# Song assets

`songs.json` — famous songs pool for Blindly Ranked.

## Fields

| Field | Meaning |
| --- | --- |
| `title` / `name` | Song title |
| `artist` | Primary artist credit |
| `releaseYear` | Approximate release year |
| `spotifyStreams` | Approximate stream/download-style popularity count (gameplay) |
| `youtubeVideoId` | Official/popular YouTube video id for embed; may be `null` |
| `photo` | Optional cover thumb under `/assets/songs/photos/` |
| `photoOk` | `true` when a real JPG cover exists |

## Honesty

Stream counts and years are approximate for ranking gameplay. YouTube IDs prefer well-known official/popular uploads; missing ids are `null` and those tracks are excluded from draws that require a player.

## Regenerate

```bash
python3 scripts/generate_songs_dataset.py
python3 scripts/generate_songs_dataset.py --sync-photos
python3 scripts/enrich_catalog_photos.py --only=songs
python3 scripts/fill_missing_media.py --only=songs
```