# Frontend foundation

## Purpose

The Next.js app is the consumption layer of the platform:

`Snowflake Gold → FastAPI → Next.js`

This phase builds the dashboard shell, reusable components, and realistic mock data so UI work can proceed before Gold tables and FastAPI exist.

## What was intentionally not done

- No Azure, Synapse, or Snowflake resources.
- No FastAPI client yet. `src/lib/api.ts` returns local JSON.
- No chart library. SVG components keep the dependency list to Next.js, React, and TypeScript.
- The local Olist CSVs under `data/raw/olist/` are not read by the frontend.

## App structure

```text
frontend/src/
├── app/
│   ├── layout.tsx                 Root document, fonts, metadata
│   └── (dashboard)/               Shared analytics chrome, URL unchanged
│       ├── layout.tsx             AppShell
│       ├── page.tsx               Overview
│       ├── sales/page.tsx
│       ├── products/page.tsx
│       └── customers/page.tsx
├── components/
│   ├── layout/                    Sidebar, header, responsive shell
│   ├── charts/                    Area, bar, and donut
│   ├── tables/                    Sortable DataTable
│   └── ui/                        KPI cards, section cards, badges
├── data/mock/                     JSON fixtures
└── lib/
    ├── api.ts                     Data access boundary
    ├── format.ts                  BRL / number / percent helpers
    └── types.ts                   Mock contracts, not Gold schema
```

## Design decisions

1. **Server Components for pages.** Pages load mock data on the server and pass serializable props into client charts and tables.
2. **One API module.** When FastAPI is ready, only `api.ts` should change. The UI stays on the same TypeScript types until Gold is designed.
3. **Mock ≠ warehouse schema.** JSON uses dashboard-friendly names (`gmv`, `averageTicket`). Gold models will be designed in dbt later.
4. **Customer grain.** Unique-customer KPIs use `customer_unique_id`. The UI copy calls this out because `customer_id` is unique per order in Olist.
5. **CSS Modules.** Styling stays in the Next.js defaults. No Tailwind, no icon pack, no chart package.
6. **Cache Components.** Left enabled from `create-next-app`. Mock imports are static, so pages can prerender.

## How to run

From `frontend/`:

```bash
npm install
npm run dev
```

Checks: `npm test`, `npm run typecheck`, `npm run lint`, `npm run build`.
