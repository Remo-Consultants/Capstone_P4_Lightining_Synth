"""
Dolma-compatible writer: writes JSONL (one JSON object per line) for ingestion by Dolma.

Optional: if 'dolma' package is installed, could use dolma.writer instead.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import List

from lightning_synth.schema import Record
from lightning_synth.writer import BaseWriter, _record_to_row


class DolmaWriter(BaseWriter):
    """
    Writes records as JSONL (one document per line), compatible with Dolma ingestion.
    TODO: Use dolma.writer.DolmaDatasetWriter when available for append-safe streaming.
    """

    def __init__(self, out_dir: Path, batch_size: int = 50, start_part_index: int = 0):
        super().__init__(out_dir, batch_size, start_part_index)

    def _flush(self) -> None:
        if not self.buffer:
            return
        part_path = self.out_dir / f"part-{self.file_counter:05d}.jsonl"
        with open(part_path, "w", encoding="utf-8") as f:
            for r in self.buffer:
                f.write(json.dumps(_record_to_row(r), ensure_ascii=False) + "\n")
        self._update_manifest(part_path, len(self.buffer))
        self.file_counter += 1
        self.buffer.clear()
