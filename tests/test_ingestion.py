"""测试接入清单与已完成原始文件，不构造分析数据。"""

import hashlib
import json
from pathlib import Path

import pyarrow.parquet as pq

ROOT = Path(__file__).resolve().parents[1]


def test_frozen_design_hashes():
    base = ROOT / "docs/baseline-v1"
    manifest = json.loads((base / "manifest.json").read_text())
    assert manifest["revision"] == 112
    for name, sha in manifest["files"].items():
        assert hashlib.sha256((base / name).read_bytes()).hexdigest() == sha


def test_source_manifest_excludes_embeddings():
    spec = json.loads((ROOT / "config/source-manifest.json").read_text())
    assert len(spec["files"]) == 15
    assert sum(f["size"] for f in spec["files"]) == 13888239960
    assert not any("emb" in f["path"] for f in spec["files"])


def test_ods_record_identity_and_counts():
    folders = list((ROOT / "data/staging/ods").glob("*/_manifest.json"))
    assert folders
    for stamp in folders:
        meta = json.loads(stamp.read_text())
        pf = [pq.ParquetFile(p) for p in stamp.parent.glob("part-*.parquet")]
        assert sum(p.metadata.num_rows for p in pf) == meta["rows"]
        first = (
            pf[0]
            .read_row_group(
                0,
                columns=[
                    "source_record_id",
                    "source_file",
                    "source_revision",
                    "source_locator",
                ],
            )
            .slice(0, 100)
            .to_pylist()
        )
        for row in first:
            expected = hashlib.sha256(
                f"{row['source_revision']}|{row['source_file']}|{row['source_locator']}".encode()
            ).hexdigest()
            assert row["source_record_id"] == expected
