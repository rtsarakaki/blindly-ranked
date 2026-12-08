# Atletas olímpicas

`olympian-women.json` — metade feminina do mesmo ranking de atletas olímpicos. Não existe categoria separada: a página `/atletas-olimpicos` carrega os dois pools juntos. `/atletas-olimpicas` redireciona para essa página.

## Fields

| Field | Meaning |
| --- | --- |
| `name` | Display name |
| `sport` | Modalidade, visível durante a partida |
| `country` | País ou comitê, não aparece no cartão |
| `birthYear` | Ano de nascimento, oculto até a revelação |
| `medalCount` | Total de medalhas olímpicas usado no ranking |
| `debutYear` | Ano da estreia olímpica, oculto até a revelação |
| `photo` | Caminho local em `/assets/olympians/photos/` |
| `photoOk` | `true` quando existe um JPG utilizável |

## Honesty

Totais de medalhas, nascimentos e estreias vêm da lista curada do jogo. Fotos preferem a miniatura da Wikipedia.

## Regenerate

```bash
python3 scripts/generate_olympians_dataset.py
```
