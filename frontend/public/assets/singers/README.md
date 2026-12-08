# Cantores e cantoras

`singers.json` — pool único de cantores e cantoras para Blindly Ranked.

## Fields

| Field | Meaning |
| --- | --- |
| `name` | Display name |
| `birthYear` | Year of birth |
| `group` | Band or duo when the debut year is the group's; omitted for solo |
| `origin` | `Brasil` for the Brazilian pool |
| `netWorthMillions` | Approximate net worth in millions of USD; null when unknown |
| `debutYear` | Solo debut, or group debut when `group` is set; null when unknown |
| `photo` | Local path under `/assets/singers/photos/` |
| `photoOk` | `true` when a real JPG exists |

## Honesty

Birth years, fortunes and debut years are the curated gameplay list. Fortunes are approximate millions of USD, not audited figures. Photos prefer Wikimedia. Seu Jorge was listed twice and is stored once. Gustavo Mioto corrects the list spelling Gusttavo Mioto. Danni Carlos has no usable Wikimedia portrait, so she stays out of draws.

Eight singers use the band row instead of the solo row: Freddie Mercury (Queen), Bono (U2), Mick Jagger (Rolling Stones), Axl Rose (Guns N' Roses), Kurt Cobain (Nirvana), Jon Bon Jovi (Bon Jovi), Adam Levine (Maroon 5), Chris Martin (Coldplay).

## Regenerate

```bash
python3 scripts/generate_singers_dataset.py
python3 scripts/generate_singers_dataset.py --sync-photos
python3 scripts/fill_missing_media.py --only=singers
```
