"""使用真实发布快照，逐页核对应用运行和指标卡。"""

import json
from pathlib import Path

import pandas as pd
from streamlit.testing.v1 import AppTest

R = Path(__file__).resolve().parents[1]
results = []
for profile in ["dev", "full"]:
    pointer = R / "data/publish" / profile / "current.json"
    if not pointer.exists():
        continue
    version = json.loads(pointer.read_text())["version"]
    base = pointer.parent / version
    for page in ["整体概况", "用户行为", "内容与创作者", "跨域行为", "数据质量"]:
        app = AppTest.from_file(str(R / "app/main.py"), default_timeout=60).run()
        app.sidebar.selectbox[0].set_value(profile).run()
        app.sidebar.radio[0].set_value(page).run()
        assert not app.exception, [(x.message) for x in app.exception]
        if page == "整体概况":
            overview = pd.read_parquet(base / "ads_overview_day.parquet")
            assert app.metric[1].value == f"{int(overview.view_count.sum()):,}"
        results.append(
            {"profile": profile, "version": version, "page": page, "passed": True}
        )
assert results, "缺少发布快照"
(R / "manifests/dashboard-tests.json").write_text(
    json.dumps(results, ensure_ascii=False, indent=2)
)
print(json.dumps(results, ensure_ascii=False))
