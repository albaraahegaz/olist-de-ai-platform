import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location(
    "extract_synapse_notebook",
    ROOT / "scripts" / "extract_synapse_notebook.py",
)
extract_mod = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(extract_mod)


def test_extract_defines_display_for_batch_jobs(tmp_path: Path) -> None:
    notebook = tmp_path / "job.ipynb"
    notebook.write_text(
        json.dumps(
            {
                "cells": [
                    {"cell_type": "markdown", "source": ["# ignore"]},
                    {"cell_type": "code", "source": ["display(orders_df)\n"]},
                ]
            }
        ),
        encoding="utf-8",
    )
    job = extract_mod.extract(notebook)
    assert job.index("SparkSession.builder.getOrCreate()") < job.index("display(orders_df)")
    assert job.index("def display(") < job.index("display(orders_df)")


def test_extract_real_silver_notebook_stubs_display() -> None:
    notebook = ROOT / "synapse" / "notebooks" / "04_silver_lake_database.ipynb"
    job = extract_mod.extract(notebook)
    assert "SparkSession.builder.getOrCreate()" in job
    assert "def display(" in job
    assert job.count("display(") > 1
