# Blindly Ranked

Jogo de ranking às cegas (jogadores de futebol, atletas olímpicos, atores, atrizes, filmes, músicas, países, bandas e times). **Produção é frontend-only** — Next.js carrega catálogos e mídia de `frontend/public/assets`. A pasta `backend/` (FastAPI de experimento) **não** é usada no deploy.

## Deploy na Vercel (painel — manual)

Conecte o repo no [Dashboard](https://vercel.com/new) e configure:

| Setting | Valor |
|---------|--------|
| **Root Directory** | `frontend` |
| **Framework Preset** | Next.js (`frontend/vercel.json` já define `"framework": "nextjs"`) |
| Install / Build | padrão (`npm install` / `npm run build` dentro de `frontend`) |

Não é necessário Vercel CLI nem build hacks na raiz do monorepo. O `backend/` Python fica no Git só como legado e **não** entra no runtime publicado.

Antes de publicar, valide localmente:

```bash
cd frontend
npm install
npm run build
```

## Desenvolvimento

```bash
cd frontend
npm install
npm run dev
```

Abra [http://localhost:3000](http://localhost:3000).

Catálogos JSON e fotos/clips ficam em `frontend/public/assets/{players,actors,actresses,films,songs,olympians,olympian-women}/`. As fotos de atletas olímpicos, homens e mulheres, ficam juntas em `olympians/photos/`. Scripts em `scripts/` regeneram/enriquecem esses assets offline; não fazem parte do runtime publicado.

## Estrutura

| Pasta | Papel |
|-------|--------|
| `frontend/` | App Next.js publicado na Vercel |
| `frontend/public/assets/` | Catálogos + mídia estática |
| `backend/` | Protótipo FastAPI legado — **não** necessário em produção |
| `scripts/` | Geração/enriquecimento de datasets (Python, local) |
