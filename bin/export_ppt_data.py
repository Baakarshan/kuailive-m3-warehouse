"""Export the published full-profile results as Excel-friendly CSV for the team."""
from pathlib import Path
import json
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
PUB = ROOT / 'data/publish/full'
VERSION = json.loads((PUB / 'current.json').read_text())['version']
OUT = ROOT / 'artifacts/ppt-materials/data/ads'
OUT.mkdir(parents=True, exist_ok=True)
records = []
for source in sorted((PUB / VERSION).glob('*.parquet')):
    df = pd.read_parquet(source)
    for col in df:
        if df[col].dtype == object:
            df[col] = df[col].map(lambda v: json.dumps(v.tolist(), ensure_ascii=False) if hasattr(v, 'tolist') else v)
    target = OUT / (source.stem + '.csv')
    df.to_csv(target, index=False, encoding='utf-8-sig')
    records.append({'file': str(target.relative_to(OUT.parent)), 'rows': len(df), 'columns': list(df.columns)})
(OUT.parent / 'ads-manifest.json').write_text(json.dumps({'version': VERSION, 'tables': records}, ensure_ascii=False, indent=2))
print(f'Exported {len(records)} tables from {VERSION}')
