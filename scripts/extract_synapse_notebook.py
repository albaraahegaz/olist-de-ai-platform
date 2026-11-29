"""Copy PySpark code cells from a Synapse notebook into a batch .py job."""

from __future__ import annotations

import json
import sys
from pathlib import Path

# Synapse Studio injects spark and display(); az synapse spark job submit does not.
BATCH_PREAMBLE = """
from pyspark.sql import SparkSession

spark = SparkSession.builder.getOrCreate()


def display(obj=None, **kwargs):
    if obj is None:
        return
    show = getattr(obj, "show", None)
    if callable(show):
        show(truncate=False)
    else:
        print(obj)
""".lstrip()


def extract(notebook: Path) -> str:
    payload = json.loads(notebook.read_text(encoding="utf-8"))
    blocks: list[str] = [BATCH_PREAMBLE]
    for cell in payload.get("cells", []):
        if cell.get("cell_type") != "code":
            continue
        source = cell.get("source", [])
        text = "".join(source) if isinstance(source, list) else str(source)
        if text.strip():
            blocks.append(text.rstrip() + "\n")
    if len(blocks) == 1:
        raise SystemExit(f"No code cells in {notebook}")
    return "\n".join(blocks)


def main() -> None:
    if len(sys.argv) != 3:
        raise SystemExit("Usage: extract_synapse_notebook.py <notebook.ipynb> <out.py>")
    notebook = Path(sys.argv[1])
    output = Path(sys.argv[2])
    output.write_text(extract(notebook), encoding="utf-8")
    print(f"Wrote {output} ({output.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
