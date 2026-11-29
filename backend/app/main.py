import httpx
from fastapi import Depends, FastAPI, Header, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from app.assistant import ask
from app.config import settings
from app import snapshot

app = FastAPI(title="Olist Gold API", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[origin.strip() for origin in settings.cors_origins.split(",") if origin.strip()],
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)


class AssistantRequest(BaseModel):
    question: str = Field(min_length=3, max_length=2000)


def require_api_key(x_api_key: str | None = Header(default=None, alias="X-API-Key")) -> None:
    if settings.api_key and x_api_key != settings.api_key:
        raise HTTPException(status_code=401, detail="Invalid API key")


@app.get("/health")
def health() -> dict:
    gold = snapshot.status()
    return {
        "status": "ok",
        "role": settings.snowflake_role,
        "assistant": "groq" if settings.groq_api_key else "disabled",
        "snapshotAt": gold.get("snapshotAt"),
        "snapshotReady": gold.get("ready"),
    }


@app.get("/v1/gold/status", dependencies=[Depends(require_api_key)])
def gold_status() -> dict:
    return snapshot.status()


@app.post("/v1/gold/refresh", dependencies=[Depends(require_api_key)])
def gold_refresh() -> dict:
    result = snapshot.refresh()
    if result.get("errors") and not result.get("ready"):
        raise HTTPException(status_code=503, detail=result)
    return result


@app.get("/v1/overview", dependencies=[Depends(require_api_key)])
def overview() -> dict:
    return snapshot.serve("overview")


@app.get("/v1/sales", dependencies=[Depends(require_api_key)])
def sales() -> dict:
    return snapshot.serve("sales")


@app.get("/v1/products", dependencies=[Depends(require_api_key)])
def products() -> dict:
    return snapshot.serve("products")


@app.get("/v1/customers", dependencies=[Depends(require_api_key)])
def customers() -> dict:
    return snapshot.serve("customers")


@app.get("/v1/reviews", dependencies=[Depends(require_api_key)])
def reviews() -> dict:
    try:
        return snapshot.serve("reviews")
    except Exception as exc:
        raise HTTPException(status_code=503, detail=f"Review intelligence is not ready: {exc}") from exc


@app.post("/v1/assistant", dependencies=[Depends(require_api_key)])
def assistant(body: AssistantRequest) -> dict:
    try:
        return ask(body.question)
    except httpx.HTTPStatusError as exc:
        raise HTTPException(status_code=502, detail=f"Groq API error: {exc.response.status_code}") from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
