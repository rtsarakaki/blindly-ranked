# Blindly Ranked (frontend)

App Next.js **frontend-only**. Catálogos e mídia vêm de `public/assets` (importados no build). Sem dependência do FastAPI em `../backend`.

## Scripts

```bash
npm install
npm run dev      # http://localhost:3000
npm run build    # produção (mesmo comando da Vercel)
npm run start    # serve o build local
npm run lint
```

Requer Node **≥ 20.9**.

## Vercel (manual no painel)

Ao importar o GitHub no Dashboard:

- **Root Directory:** `frontend`
- **Framework:** Next.js (ver `vercel.json` nesta pasta)

Sem deploy via CLI — só conectar o repo e publicar no painel. Detalhes: [README na raiz](../README.md).
