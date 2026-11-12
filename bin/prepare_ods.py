"""流式生成带稳定来源位置的 ODS Parquet；CSV 记录序号按解析记录计数。"""

import argparse
import csv
import hashlib
import json
import time
from pathlib import Path

import pyarrow as pa
import pyarrow.csv as pc
import pyarrow.parquet as pq

R = Path(__file__).resolve().parents[1]
spec = json.loads((R / "config/source-manifest.json").read_text())
rev = spec["revision"]
p = argparse.ArgumentParser()
p.add_argument("--file")
a = p.parse_args()
for f in spec["files"]:
    name = f["path"]
    if a.file and name != a.file:
        continue
    src = R / "data/raw" / rev / name
    if not src.exists():
        raise FileNotFoundError(src)
    out = R / "data/staging/ods" / Path(name).stem
    stamp = out / "_manifest.json"
    if stamp.exists() and json.loads(stamp.read_text()).get("source_revision") == rev:
        print("existing", name, flush=True)
        continue
    out.mkdir(parents=True, exist_ok=True)
    count = 0
    part = 0
    started = time.time()
    sample = []
    schema = None

    def save(batch, locator, name=name, out=out):
        global count, part, schema
        t = (
            pa.Table.from_batches([batch])
            if isinstance(batch, pa.RecordBatch)
            else batch
        )
        length = len(t)
        for i, field in enumerate(t.schema):
            if pa.types.is_timestamp(field.type) and field.type.unit == "ns":
                t = t.set_column(
                    i,
                    field.name,
                    t.column(i).cast(pa.timestamp("us", tz=field.type.tz)),
                )
        ids = [
            hashlib.sha256(f"{rev}|{name}|{x}".encode()).hexdigest() for x in locator
        ]
        for key, val in [
            ("source_record_id", ids),
            ("source_locator", locator),
            ("source_file", [name] * length),
            ("source_revision", [rev] * length),
        ]:
            t = t.append_column(key, pa.array(val, pa.string()))
        pq.write_table(t, out / f"part-{part:06d}.parquet", compression="snappy")
        part += 1
        count += length
        schema = str(t.schema)

    if name.endswith(".csv"):
        with src.open(newline="") as fh:
            header = next(csv.reader(fh))
        reader = pc.open_csv(
            src,
            read_options=pc.ReadOptions(block_size=16 * 1024 * 1024),
            parse_options=pc.ParseOptions(newlines_in_values=True),
            convert_options=pc.ConvertOptions(
                column_types={h: pa.string() for h in header}, strings_can_be_null=True
            ),
        )
        for batch in reader:
            offset = count
            save(batch, [f"record:{i}" for i in range(offset, offset + len(batch))])
    else:
        pf = pq.ParquetFile(src)
        for rg in range(pf.num_row_groups):
            offset = 0
            for batch in pf.iter_batches(batch_size=131072, row_groups=[rg]):
                save(
                    batch,
                    [
                        f"rowgroup:{rg}:row:{i}"
                        for i in range(offset, offset + len(batch))
                    ],
                )
                offset += len(batch)
    result = {
        "file": name,
        "source_revision": rev,
        "rows": count,
        "parts": part,
        "schema": schema,
        "parse_failures": 0,
        "seconds": round(time.time() - started, 2),
    }
    stamp.write_text(json.dumps(result, ensure_ascii=False, indent=2))
    print(json.dumps(result, ensure_ascii=False), flush=True)
