# Olist Analytics Frontend

Next.js 16 App Router dashboard for the DEPI graduation project.

This app is the UI layer in the agreed flow:

`Snowflake Gold → FastAPI → Next.js`

It reads FastAPI (`NEXT_PUBLIC_API_BASE_URL`). FastAPI serves a **Gold snapshot** from disk. This app never connects to Snowflake.

## Run locally

From the repo root, one script starts FastAPI (port 8001) and Next.js (port 3000):

```powershell
.\start.ps1
```

Open [http://localhost:3000](http://localhost:3000). Click **Refresh Gold** to rebuild the snapshot from Snowflake.

Or start Next.js alone (uses mock JSON if `.env.local` has no API URL):

```bash
cd frontend
npm install
npm run dev
```

## Checks

```bash
npm test
npm run typecheck
npm run lint
npm run build
```

## Routes

| Path | View |
| --- | --- |
| `/` | Marketplace overview and KPI cards |
| `/sales` | Orders, GMV, payments, delivery |
| `/products` | Category and catalog analytics |
| `/customers` | Geography, repeat purchase, LTV |
| `/reviews` | Review sentiment and keyword themes |
| `/assistant` | Natural-language Gold questions |

## Data

When `NEXT_PUBLIC_API_BASE_URL` is set, pages load from FastAPI. Mock JSON in `src/data/mock/` is the fallback. Do not query Snowflake from this package.

See `docs/frontend.md` in the repository root for structure and design decisions.
