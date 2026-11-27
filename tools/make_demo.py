import os
import sys
import time
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "source"))
tmp = tempfile.mkdtemp(prefix="gkt_preview_")
os.environ["GKT_DATA_DIR"] = tmp

from store import Store, PRESETS

store = Store()
mods = PRESETS["行测"]["modules"]
for i in range(12):
    base = [500, 1960, 700, 2100, 1600, 300]
    wobble = [-70, 40, 25, 55, -30, 10]
    seconds = [max(180, base[j] + (i - 6) * (j - 2) * 4 + wobble[j]) for j in range(6)]
    total = sum(seconds)
    score_base = [6, 26, 7, 28, 21, 3]
    score_wobble = [0, 2, -1, 1, 2, 0]
    scores = [max(0, score_base[j] + score_wobble[j] + (1 if (i + j) % 4 == 0 else 0))
              for j in range(6)]
    store.add_run({
        "name": f"第 {i + 1} 套 · 2025 国考行政执法",
        "preset": "行测",
        "date": f"2026-{(i % 12) + 1:02d}-{i + 5:02d} 09:00",
        "created": time.time() + i * 100,
        "total": total,
        "modules": [{"name": mods[j]["name"], "seconds": seconds[j],
                     "target": mods[j]["target_min"] * 60, "score": scores[j]} for j in range(6)],
    })
print(tmp)
print(len(store.runs()), "runs")
