"""Tests for Parquet writer: valid file, readable by pyarrow.dataset."""
import pytest
from pathlib import Path
import pyarrow as pa
import pyarrow.parquet as pq
import pyarrow.dataset as ds

from lightning_synth.schema import Record
from lightning_synth.writer import ParquetWriter, get_writer, get_manifest_part_count


def _make_record(i: int) -> Record:
    return {
        "id": f"id-{i}",
        "model_size": "1B",
        "language": "en",
        "domain": "synthetic",
        "cot_id": "FND-LEX-HI",
        "cot_style": "linguistic_parse",
        "text": "Sample COT text " * 10,
        "token_len": 1024,
        "source": "synthetic",
        "license": "CC-BY-4.0",
        "timestamp": "2025-01-01T12:00:00+00:00",
    }


def test_parquet_writer_produces_valid_file(tmp_path):
    """Writer produces a valid Parquet file readable by pyarrow.dataset."""
    writer = ParquetWriter(tmp_path, batch_size=2)
    writer.add(_make_record(1))
    writer.add(_make_record(2))
    writer.close()
    part = tmp_path / "part-00000.parquet"
    assert part.exists()
    table = pq.read_table(part)
    assert table.num_rows == 2
    assert table.column("model_size")[0].as_py() == "1B"
    dataset = ds.dataset(str(part), format="parquet")
    assert dataset.count_rows() == 2


def test_parquet_writer_manifest(tmp_path):
    """Manifest lists part file, row count, checksum."""
    writer = ParquetWriter(tmp_path, batch_size=2)
    writer.add(_make_record(1))
    writer.add(_make_record(2))
    writer.close()
    import json
    manifest = json.loads((tmp_path / "manifest.json").read_text())
    assert len(manifest["parts"]) == 1
    assert manifest["parts"][0]["rows"] == 2
    assert "checksum" in manifest["parts"][0]
    assert manifest["total_rows"] == 2


def test_get_manifest_part_count(tmp_path):
    assert get_manifest_part_count(tmp_path) == 0
    (tmp_path / "manifest.json").write_text('{"parts": [{"filename": "a"}, {"filename": "b"}]}')
    assert get_manifest_part_count(tmp_path) == 2


def test_get_writer_parquet(tmp_path):
    w = get_writer("parquet", tmp_path, batch_size=5)
    assert isinstance(w, ParquetWriter)


def test_get_writer_csv(tmp_path):
    w = get_writer("csv", tmp_path, batch_size=5)
    from lightning_synth.writer import CSVWriter
    assert isinstance(w, CSVWriter)


def test_get_writer_dolma(tmp_path):
    w = get_writer("dolma", tmp_path, batch_size=5)
    from lightning_synth.writer_dolma import DolmaWriter
    assert isinstance(w, DolmaWriter)
