# Blindly Ranked

Jogo de ranking às cegas (futebol, Hollywood, filmes, músicas). **Produção é frontend-only** — Next.js carrega catálogos e mídia de `frontend/public/assets`. A pasta `backend/` (FastAPI de experimento) **não** é usada no deploy.

## Deploy na Vercel

1. Importe o repositório no [Vercel Dashboard](https://vercel.com/new).
2. Em **Root Directory**, escolha `frontend` (obrigatório — o app Next.js fica nessa pasta).
3. Framework Preset: **Next.js** (já definido em `frontend/vercel.json`).
4. Deploy.

Comandos locais (equivalente ao build da Vercel):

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

Catálogos JSON e fotos/clips ficam em `frontend/public/assets/{players,actors,actresses,films,songs}/`. Scripts em `scripts/` regeneram/enriquecem esses assets offline; não fazem parte do runtime publicado.

## Estrutura

| Pasta | Papel |
|-------|--------|
| `frontend/` | App Next.js publicado na Vercel |
| `frontend/public/assets/` | Catálogos + mídia estática |
| `backend/` | Protótipo FastAPI legado — **não** necessário em produção |
| `scripts/` | Geração/enriquecimento de datasets (Python, local) |
