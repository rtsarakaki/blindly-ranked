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

## Vercel

No projeto Vercel, defina **Root Directory** = `frontend`. O arquivo `vercel.json` desta pasta marca o framework como Next.js.

Detalhes: [README na raiz do repositório](../README.md).
