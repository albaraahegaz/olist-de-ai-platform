# Olist Data Engineering & AI Platform

End-to-end analytics platform on the **Olist Brazilian E-Commerce** dataset: Azure lakehouse (Project 24 Lake Database) → Snowflake/dbt Gold → FastAPI → Next.js, plus a guarded natural-language assistant and review intelligence.

The browser never connects to Snowflake. Application SQL is read-only Gold. Generated assistant SQL is validated before it runs.

```text
Olist CSV
  → ADLS Gen2 Bronze
  → Synapse Spark / PySpark  →  ADLS Gen2 Silver + Lake DB olist_lake
  → Synapse Serverless SQL (shared metadata, not OPENROWSET)
  → Snowflake stage / COPY INTO STAGING
  → dbt (STG → INT → GOLD)
  → FastAPI (OLIST_APP_RO, disk snapshot)
  → Next.js dashboard
```

## Stack

| Layer | Technology |
| --- | --- |
| Lake | Azure Data Lake Storage Gen2, Azure Synapse Spark, Lake Database, Serverless SQL |
| Warehouse | Snowflake, dbt Core (`dbt-snowflake`) |
| API | Python, FastAPI |
| UI | Next.js 16, React, TypeScript |
| AI | Groq Qwen (NL → guarded SELECT → English), Hugging Face DistilBERT (review sentiment), keyword themes |
| Ops | GitHub Actions CI (tests) and Pipeline (Spark job + dbt) |

## What the app shows

- **Overview, sales, products, customers** — KPIs and charts from Snowflake Gold (served from a disk snapshot so opening the site does not wake `COMPUTE_WH`)
- **Reviews** — predicted sentiment (fine-tuned multilingual DistilBERT) and keyword themes (delivery, packaging, product, price, support)
- **Assistant** — plain-language questions; Qwen writes SQL; FastAPI allows only `SELECT`/`WITH` on an allowlist of GOLD tables with `LIMIT` ≤ 200

## Repository

```text
synapse/     Spark notebook + Serverless SQL proof
snowflake/   App role grants and AI tables
dbt/         Staging, intermediate, Gold models and tests
backend/    FastAPI, snapshot cache, assistant, ML scripts
frontend/    Next.js dashboard
.github/     ci.yml (push) · pipeline.yml (weekly / Run workflow)
start.ps1    Local API :8001 + Next.js :3000
```

## Run locally

```powershell
# Backend
cd backend
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env   # fill Snowflake; SNOWFLAKE_ROLE=OLIST_APP_RO

# Frontend
cd ..\frontend
copy .env.example .env.local
# NEXT_PUBLIC_API_BASE_URL=http://127.0.0.1:8001

# From repo root
.\start.ps1
```

Open [http://localhost:3000](http://localhost:3000). Click **Refresh Gold** to rebuild the snapshot from Snowflake. Close the two console windows to stop.

Do not commit `.env`, `backend/cache/`, `backend/models/`, or datasets.

## Security and cost

- Frontend → FastAPI only
- FastAPI uses role `OLIST_APP_RO` (SELECT on GOLD; INSERT only on `ASSISTANT_QUERY_CACHE`)
- Assistant SQL is not executed raw: single statement, GOLD allowlist, no DDL/DML
- Warehouse: X-Small, auto-suspend 60s
- Spark pool is started only for notebooks or Pipeline, then the session is ended
- Pipeline does **not** run on every push (that would start Spark)

## GitHub Actions

| Workflow | When | What |
| --- | --- | --- |
| [CI](.github/workflows/ci.yml) | Push / PR | Backend pytest, frontend typecheck and unit tests. No cloud. |
| [Pipeline](.github/workflows/pipeline.yml) | Sunday 02:00 UTC or **Run workflow** | Extract Spark notebook → ADLS → `sparkdepi` → dbt seed/run/test |

Olist is a static historical dump. Pipeline is a repeatable batch job for operations practice, not new daily data.

## Project 24

Synapse Spark creates/registers tables in Lake Database `olist_lake` on Silver Parquet. The same tables are queried from **Serverless SQL** using shared metadata (`synapse/sql/05_serverless_sql_proof.sql`). That is the assignment proof. Snowflake Gold is the analytics warehouse for the product, not a substitute for that proof.

## License

Private graduation repository. Dataset: [Olist Brazilian E-Commerce](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) (respect Kaggle terms).
