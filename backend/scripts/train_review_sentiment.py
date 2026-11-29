"""Fine-tune a Hugging Face sentiment model on Olist review comments, then score Gold."""

from __future__ import annotations

import json
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from app.config import settings  # noqa: E402
from app.db import connect  # noqa: E402

BASE_MODEL = "lxyuan/distilbert-base-multilingual-cased-sentiments-student"
MODEL_DIR = ROOT / "models" / "review-sentiment"
METRICS_PATH = MODEL_DIR / "metrics.json"
MODEL_VERSION = "olist-transfer-v1"
LABELS = ["negative", "neutral", "positive"]
STAR_TO_LABEL = {1: 0, 2: 0, 3: 1, 4: 2, 5: 2}


def _fetch_comments(limit: int | None = None) -> list[dict]:
    limit_sql = f" LIMIT {int(limit)}" if limit else ""
    candidates = [
        """
        SELECT review_id, order_id, review_score, review_comment_message
        FROM STG.STG_REVIEWS
        WHERE review_comment_message IS NOT NULL
          AND LENGTH(TRIM(review_comment_message)) >= 8
        """,
        """
        SELECT "review_id" AS review_id, "order_id" AS order_id,
               "review_score" AS review_score, "review_comment_message" AS review_comment_message
        FROM STAGING.REVIEWS
        WHERE "review_comment_message" IS NOT NULL
          AND LENGTH(TRIM("review_comment_message")) >= 8
        """,
    ]
    connection = connect(role="ACCOUNTADMIN")
    try:
        cursor = connection.cursor()
        last_error: Exception | None = None
        for sql in candidates:
            try:
                cursor.execute(sql + limit_sql)
                columns = [col[0].lower() for col in cursor.description]
                return [dict(zip(columns, row)) for row in cursor.fetchall()]
            except Exception as exc:  # noqa: BLE001
                last_error = exc
        raise RuntimeError(f"Could not read review comments: {last_error}") from last_error
    finally:
        connection.close()


def _label_id(score: int) -> int | None:
    try:
        return STAR_TO_LABEL[int(score)]
    except (KeyError, TypeError, ValueError):
        return None


def train(rows: list[dict], sample_size: int = 8000, epochs: int = 1) -> dict:
    from datasets import Dataset, DatasetDict
    from sklearn.metrics import accuracy_score, f1_score
    from transformers import (
        AutoModelForSequenceClassification,
        AutoTokenizer,
        Trainer,
        TrainingArguments,
    )

    labeled = []
    for row in rows:
        label = _label_id(row["review_score"])
        text = (row.get("review_comment_message") or "").strip()
        if label is None or len(text) < 8:
            continue
        labeled.append({"text": text, "label": label})
    if len(labeled) < 200:
        raise RuntimeError(f"Not enough labeled comments to train ({len(labeled)})")

    labeled = labeled[:sample_size]
    split = max(40, int(len(labeled) * 0.15))
    train_rows = labeled[split:]
    eval_rows = labeled[:split]
    dataset = DatasetDict(
        {
            "train": Dataset.from_list(train_rows),
            "eval": Dataset.from_list(eval_rows),
        }
    )

    if settings.hf_token:
        os.environ["HF_TOKEN"] = settings.hf_token

    tokenizer = AutoTokenizer.from_pretrained(BASE_MODEL, token=settings.hf_token or None)

    def tokenize(batch):
        return tokenizer(batch["text"], truncation=True, padding="max_length", max_length=96)

    tokenized = dataset.map(tokenize, batched=True)
    model = AutoModelForSequenceClassification.from_pretrained(
        BASE_MODEL,
        num_labels=3,
        id2label={0: "negative", 1: "neutral", 2: "positive"},
        label2id={"negative": 0, "neutral": 1, "positive": 2},
        ignore_mismatched_sizes=True,
        token=settings.hf_token or None,
    )

    def compute_metrics(eval_pred):
        logits, labels = eval_pred
        preds = logits.argmax(axis=-1)
        return {
            "accuracy": float(accuracy_score(labels, preds)),
            "f1_macro": float(f1_score(labels, preds, average="macro")),
        }

    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    args = TrainingArguments(
        output_dir=str(MODEL_DIR / "checkpoints"),
        num_train_epochs=epochs,
        per_device_train_batch_size=8,
        per_device_eval_batch_size=16,
        eval_strategy="epoch",
        save_strategy="no",
        learning_rate=2e-5,
        logging_steps=50,
        report_to=[],
        fp16=False,
        use_cpu=True,
    )
    trainer = Trainer(
        model=model,
        args=args,
        train_dataset=tokenized["train"],
        eval_dataset=tokenized["eval"],
        compute_metrics=compute_metrics,
        processing_class=tokenizer,
    )
    trainer.train()
    metrics = trainer.evaluate()
    trainer.save_model(str(MODEL_DIR))
    tokenizer.save_pretrained(str(MODEL_DIR))
    payload = {
        "base_model": BASE_MODEL,
        "model_version": MODEL_VERSION,
        "train_rows": len(train_rows),
        "eval_rows": len(eval_rows),
        "accuracy": metrics.get("eval_accuracy"),
        "f1_macro": metrics.get("eval_f1_macro"),
        "trained_at": datetime.now(timezone.utc).isoformat(),
    }
    METRICS_PATH.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return payload


def score_and_load(rows: list[dict], metrics: dict) -> int:
    import torch
    from transformers import AutoModelForSequenceClassification, AutoTokenizer

    tokenizer = AutoTokenizer.from_pretrained(MODEL_DIR)
    model = AutoModelForSequenceClassification.from_pretrained(MODEL_DIR)
    model.eval()

    connection = connect(role="ACCOUNTADMIN")
    cursor = connection.cursor()
    cursor.execute("TRUNCATE TABLE GOLD.REVIEW_INTELLIGENCE")
    insert_sql = """
        INSERT INTO GOLD.REVIEW_INTELLIGENCE (
            review_id, order_id, review_score, review_comment_message,
            sentiment, sentiment_confidence, model_name, model_version,
            processed_at, processing_ms
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
    """
    ready = [row for row in rows if len((row.get("review_comment_message") or "").strip()) >= 8]
    started = time.perf_counter()
    processed_at = datetime.now(timezone.utc).replace(tzinfo=None)
    step = 32
    with torch.no_grad():
        for index in range(0, len(ready), step):
            chunk = ready[index : index + step]
            texts = [(row.get("review_comment_message") or "").strip()[:4000] for row in chunk]
            tick = time.perf_counter()
            encoded = tokenizer(texts, return_tensors="pt", truncation=True, padding=True, max_length=96)
            probs = torch.softmax(model(**encoded).logits, dim=-1)
            elapsed_ms = int((time.perf_counter() - tick) * 1000 / max(len(chunk), 1))
            payload = []
            for row, text, prob in zip(chunk, texts, probs):
                label_id = int(prob.argmax().item())
                payload.append(
                    (
                        str(row.get("review_id")),
                        str(row.get("order_id")),
                        int(row.get("review_score") or 0),
                        text,
                        LABELS[label_id],
                        float(prob[label_id].item()),
                        BASE_MODEL,
                        MODEL_VERSION,
                        processed_at,
                        elapsed_ms,
                    )
                )
            cursor.executemany(insert_sql, payload)
            connection.commit()
            done = min(index + step, len(ready))
            if done % 512 == 0 or done == len(ready):
                print(f"Scored {done}/{len(ready)}")
    connection.close()
    print(f"Loaded REVIEW_INTELLIGENCE in {time.perf_counter() - started:.1f}s")
    return len(rows)


def main() -> None:
    sample = int(os.environ.get("SENTIMENT_TRAIN_ROWS", "8000"))
    score_limit = os.environ.get("SENTIMENT_SCORE_ROWS")
    print("Fetching review comments from STG.stg_reviews ...")
    fetch_limit = int(score_limit) if score_limit else None
    rows = _fetch_comments(limit=fetch_limit)
    print(f"Loaded {len(rows)} comments")
    metrics = train(rows, sample_size=sample)
    print("Training metrics:", json.dumps(metrics, indent=2))
    scored = score_and_load(rows, metrics)
    print(f"Done. Scored {scored} comments into GOLD.REVIEW_INTELLIGENCE")


if __name__ == "__main__":
    main()
