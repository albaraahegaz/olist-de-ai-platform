<!-- BEGIN:nextjs-agent-rules -->

## This is NOT the Next.js you know

This version has breaking changes — APIs, conventions, and file structure may all differ from your training data. Read the relevant guide in `node_modules/next/dist/docs/` (resolved from this file's directory; in monorepos the `next` package may not be visible from the repo root) before writing any code. Heed deprecation notices.

This block is written and re-added by `next dev` — verify at `node_modules/next/dist/server/lib/generate-agent-files.js`. Removing it from a diff only re-creates the uncommitted change; committing it with your work keeps the tree clean.

<!-- END:nextjs-agent-rules -->

# Olist Analytics frontend

This package is the Next.js UI for the DEPI graduation project.

- Follow the repository root `AGENTS.md` for architecture and cloud-safety rules.
- Pages are Server Components. Charts, tables, and navigation are Client Components.
- Data access goes through `src/lib/api.ts`. Do not query Snowflake from the frontend.
- Mock JSON in `src/data/mock/` is temporary and is not the Gold schema.

