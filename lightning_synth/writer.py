"""
Incremental writers: Parquet (and optional Dolma/CSV) with manifest and checkpointing.

Writes every N records (default 50), appends safely, and maintains output_dir/manifest.json
with part filename, row count, and checksum.
"""
from __future__ import annotations

import csv
import hashlib
import json
import logging
from pathlib import Path
from typing import Any, List, Optional

import pyarrow as pa
import pyarrow.parquet as pq

from lightning_synth.schema import Record

logger = logging.getLogger(__name__)


def _record_to_row(r: Record) -> dict[str, Any]:
    """Convert Record to writable row (timestamp as string for CSV)."""
    return {
        "id": r["id"],
        "model_size": r["model_size"],
        "language": r["language"],
        "domain": r["domain"],
        "cot_id": r["cot_id"],
        "cot_style": r["cot_style"],
        "text": r["text"],
        "token_len": r["token_len"],
        "source": r["source"],
        "license": r["license"],
        "timestamp": r["timestamp"],
    }


class BaseWriter:
    """Base writer: buffer, flush after batch_size, manifest update."""

    def __init__(self, out_dir: Path, batch_size: int = 50, start_part_index: int = 0):
        self.out_dir = Path(out_dir)
        self.batch_size = batch_size
        self.buffer: List[Record] = []
        self.file_counter = start_part_index
        self.out_dir.mkdir(parents=True, exist_ok=True)

    def _update_manifest(self, part_path: Path, row_count: int) -> None:
        manifest_path = self.out_dir / "manifest.json"
        if manifest_path.exists():
            manifest = json.loads(manifest_path.read_text())
        else:
            manifest = {"parts": [], "total_rows": 0}
        # Preserve existing total_rows when resuming
        current_total = manifest.get("total_rows", 0)
        checksum = hashlib.sha256(part_path.read_bytes()).hexdigest()
        manifest["parts"].append({
            "filename": part_path.name,
            "rows": row_count,
            "checksum": checksum,
        })
        manifest["total_rows"] = current_total + row_count
        manifest_path.write_text(json.dumps(manifest, indent=2))

    def add(self, record: Record) -> None:
        self.buffer.append(record)
        if len(self.buffer) >= self.batch_size:
            self._flush()

    def close(self) -> None:
        self._flush()

    def _flush(self) -> None:
        raise NotImplementedError


class ParquetWriter(BaseWriter):
    """Writes records in batches to part-N.parquet files; manifest lists parts and checksums."""

    def __init__(self, out_dir: Path, batch_size: int = 50, start_part_index: int = 0):
        super().__init__(out_dir, batch_size, start_part_index)

    SCHEMA = pa.schema([
        ("id", pa.string()),
        ("model_size", pa.string()),
        ("language", pa.string()),
        ("domain", pa.string()),
        ("cot_id", pa.string()),
        ("cot_style", pa.string()),
        ("text", pa.large_string()),
        ("token_len", pa.int32()),
        ("source", pa.string()),
        ("license", pa.string()),
        ("timestamp", pa.string()),
    ])

    def _flush(self) -> None:
        if not self.buffer:
            return
        rows = [_record_to_row(r) for r in self.buffer]
        table = pa.Table.from_pylist(rows, schema=self.SCHEMA)
        part_path = self.out_dir / f"part-{self.file_counter:05d}.parquet"
        pq.write_table(table, part_path, compression="zstd")
        self._update_manifest(part_path, len(self.buffer))
        self.file_counter += 1
        self.buffer.clear()


class CSVWriter(BaseWriter):
    """Writes records in batches to part-N.csv with header in first part only."""

    def __init__(self, out_dir: Path, batch_size: int = 50, start_part_index: int = 0):
        super().__init__(out_dir, batch_size, start_part_index)

    def _flush(self) -> None:
        if not self.buffer:
            return
        part_path = self.out_dir / f"part-{self.file_counter:05d}.csv"
        fieldnames = list(_record_to_row(self.buffer[0]).keys())
        with open(part_path, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=fieldnames)
            w.writeheader()
            for r in self.buffer:
                w.writerow(_record_to_row(r))
        self._update_manifest(part_path, len(self.buffer))
        self.file_counter += 1
        self.buffer.clear()


def get_manifest_part_count(out_dir: Path) -> int:
    """Return number of parts already in manifest (for resume)."""
    manifest_path = Path(out_dir) / "manifest.json"
    if not manifest_path.exists():
        return 0
    try:
        manifest = json.loads(manifest_path.read_text())
        return len(manifest.get("parts", []))
    except Exception:
        return 0


def get_writer(
    fmt: str,
    out_dir: Path,
    batch_size: int = 50,
    resume: bool = True,
) -> BaseWriter:
    """Return a writer for format parquet, csv, or dolma. If resume=True, start part index from manifest."""
    start = get_manifest_part_count(Path(out_dir)) if resume else 0
    if fmt == "parquet":
        return ParquetWriter(out_dir, batch_size=batch_size, start_part_index=start)
    if fmt == "csv":
        return CSVWriter(out_dir, batch_size=batch_size, start_part_index=start)
    if fmt == "dolma":
        from lightning_synth.writer_dolma import DolmaWriter
        return DolmaWriter(out_dir, batch_size=batch_size, start_part_index=start)
    raise ValueError(f"Unknown format: {fmt}")
