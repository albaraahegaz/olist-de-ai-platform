# Olist Gold API

FastAPI reads **Snowflake GOLD only**. The Next.js app must not connect to Snowflake.

```text
Snowflake GOLD → FastAPI → Next.js
```

SQL is a frozen catalog in `app/queries.py`. There is no endpoint that runs client SQL.

## Setup

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
```

Fill `.env` with Snowflake account, user, and password.

Before serving live data:

1. `cd ..\dbt` then `dbt run` so `mart_payment_mix` exists (new model).
2. In Snowflake, run `snowflake/sql/grant_app_readonly.sql` and set `SNOWFLAKE_ROLE=OLIST_APP_RO` if that role is granted. Until then you may use `ACCOUNTADMIN` locally only.

```powershell
uvicorn app.main:app --reload --port 8001
```

Check `http://127.0.0.1:8001/health` then `http://127.0.0.1:8001/v1/overview`.

Dashboard pages are served from a **disk snapshot** under `backend/cache/`. Opening the site does not start `COMPUTE_WH`. Click **Refresh Gold** (or `POST /v1/gold/refresh`) to rebuild the snapshot from Snowflake. The assistant still queries Gold (plus its own question cache).

From the repo root, one command starts API + web:

```powershell
.\start.ps1
```

Then open `http://localhost:3000`.

The API uses `SNOWFLAKE_ROLE=OLIST_APP_RO`. Create Gold AI tables once:

```powershell
python scripts\setup_ai_tables.py
```

Analytics assistant (Groq Qwen): `POST /v1/assistant` with `{"question":"..."}`. Generated SQL is validated before it runs. Repeat questions read `GOLD.ASSISTANT_QUERY_CACHE`.

Review intelligence (Hugging Face transfer learning):

```powershell
pip install -r requirements-ml.txt
python scripts\train_review_sentiment.py
```

Then tag comment themes (keywords, no extra model):

```powershell
python scripts\score_review_themes.py
```

Then `GET /v1/reviews`. The app only SELECTs scored comments; training and theme load use ACCOUNTADMIN.

GitHub Actions runs `pytest` and the frontend typecheck on push. It does not connect to Snowflake.

## Frontend

In `frontend/.env.local`:

```
NEXT_PUBLIC_API_BASE_URL=http://127.0.0.1:8001
```

Leave it empty to keep mock JSON.

## Tests

```powershell
pytest
```

Tests do not connect to Snowflake.
