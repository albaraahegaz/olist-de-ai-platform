# Olist Data Engineering & AI Platform

End-to-end analytics platform on the **Olist Brazilian E-Commerce** dataset: Azure lakehouse (Project 24 Lake Database) → Snowflake/dbt Gold → FastAPI → Next.js, plus a guarded natural-language assistant and review intelligence.

The browser never connects to Snowflake. Application SQL is read-only Gold. Generated assistant SQL is validated before it runs.

## Data journey

```mermaid
flowchart LR
  subgraph Azure["Azure lake"]
    CSV[Olist CSV] --> Bronze[ADLS Bronze]
    Bronze --> Spark[Synapse Spark]
    Spark --> Silver[ADLS Silver]
    Spark --> Lake["Lake DB olist_lake"]
    Lake --> SQL["Serverless SQL<br/>Project 24 proof"]
  end
  subgraph Warehouse["Snowflake"]
    Silver --> COPY["COPY INTO STAGING"]
    COPY --> dbt["dbt STG / INT / GOLD"]
    dbt --> Gold[GOLD marts]
  end
  subgraph App["Product"]
    Gold --> API["FastAPI<br/>OLIST_APP_RO"]
    API --> Web[Next.js]
  end
```

## How the assistant answers a question

The UI never talks to Snowflake. FastAPI asks Qwen for SQL, blocks anything that is not a Gold `SELECT`, runs it, then asks Qwen to explain the table.

```mermaid
sequenceDiagram
  actor User
  participant Web as Next.js
  participant API as FastAPI
  participant Cache as GOLD cache table
  participant Groq as Groq Qwen
  participant Guard as SQL guard
  participant SF as Snowflake Gold

  User->>Web: "What was total GMV?"
  Web->>API: POST /v1/assistant
  API->>Cache: lookup hash of question
  alt seen this question before
    Cache-->>API: sql + answer + rows
    API-->>Web: JSON (cached)
  else first time
    API->>Groq: Gold schema + question
    Groq-->>API: draft SQL
    API->>Guard: SELECT/WITH, GOLD allowlist, LIMIT 200
    Guard-->>API: safe SQL
    API->>SF: run as OLIST_APP_RO
    SF-->>API: result rows
    API->>Groq: question + SQL + rows
    Groq-->>API: English answer
    API->>Cache: store hash, sql, answer
    API-->>Web: answer + SQL + table
  end
```

## Dashboard pages vs live Gold

Opening Overview / Sales / Products / Customers / Reviews reads a **disk snapshot** so `COMPUTE_WH` stays asleep. **Refresh Gold** rebuilds that snapshot. The assistant is the live path (or its own question cache).

```mermaid
flowchart TB
  User[User opens a page] --> Web[Next.js]
  Web --> API[FastAPI GET /v1/...]
  API --> Hit{snapshot file<br/>on disk?}
  Hit -->|yes| JSON[Return JSON<br/>warehouse stays off]
  Hit -->|no| SF[Query Snowflake Gold]
  SF --> Write[Write backend/cache]
  Write --> JSON
  Refresh[Click Refresh Gold] --> POST[POST /v1/gold/refresh]
  POST --> SF
```

## Stack

| Layer | Technology |
| --- | --- |
| Lake | Azure Data Lake Storage Gen2, Azure Synapse Spark, Lake Database, Serverless SQL |
| Warehouse | Snowflake, dbt Core (`dbt-snowflake`) |
| API | Python, FastAPI |
| UI | Next.js 16, React, TypeScript |
| AI | Groq Qwen (NL → guarded SELECT → English), Hugging Face DistilBERT (review sentiment), keyword themes |
| Ops | GitHub Actions CI (tests), Pipeline (Spark job + dbt), Pages (static Gold snapshot) |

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
.github/     ci.yml (push) · pipeline.yml (weekly / Run workflow) · pages.yml (static demo)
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
| [GitHub Pages](.github/workflows/pages.yml) | Push to `frontend/` or **Run workflow** | Static export of the Gold snapshot. No Snowflake, no FastAPI, no assistant. |

Olist is a static historical dump. Pipeline is a repeatable batch job for operations practice, not new daily data.

## Public demo

Frozen dashboard (Overview, Sales, Products, Customers, Reviews) baked from Snowflake Gold JSON:

**https://albaraahegaz.github.io/olist-de-ai-platform/**

The assistant, Refresh Gold, and warehouse are local-only. GitHub Pages on a private repo needs a public repo (or GitHub Pro). Enable **Settings → Pages → Source: GitHub Actions** once if the first deploy is waiting.

## Project 24

Synapse Spark creates/registers tables in Lake Database `olist_lake` on Silver Parquet. The same tables are queried from **Serverless SQL** using shared metadata (`synapse/sql/05_serverless_sql_proof.sql`). That is the assignment proof. Snowflake Gold is the analytics warehouse for the product, not a substitute for that proof.

## License

Private graduation repository. Dataset: [Olist Brazilian E-Commerce](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) (respect Kaggle terms).
