"""Local JSON storage for timer settings and finished exam sets."""
import copy
import csv
import json
import os
import time
import uuid

APP_NAME = "GongkaoTimer"
DATA_FILE = "data.json"

PRESET_ORDER = ["行测", "申论", "公安"]

PRESETS = {
    "行测": {
        "total_min": 120,
        "modules": [
            {"name": "常识判断", "target_min": 8},
            {"name": "言语理解", "target_min": 33},
            {"name": "数量关系", "target_min": 12},
            {"name": "判断推理", "target_min": 35},
            {"name": "资料分析", "target_min": 27},
            {"name": "涂卡检查", "target_min": 5},
        ],
    },
    "申论": {
        "total_min": 150,
        "modules": [
            {"name": "小题一", "target_min": 25},
            {"name": "小题二", "target_min": 25},
            {"name": "小题三", "target_min": 25},
            {"name": "大作文", "target_min": 65},
            {"name": "通读检查", "target_min": 10},
        ],
    },
    # 公安专业科目不分模块：整卷一条计时，目标 120 分钟。
    "公安": {
        "total_min": 120,
        "modules": [
            {"name": "公安专业科目", "target_min": 120},
        ],
    },
}


def data_dir() -> str:
    override = os.environ.get("GKT_DATA_DIR")
    if override:
        os.makedirs(override, exist_ok=True)
        return override
    base = os.environ.get("APPDATA") or os.path.expanduser("~")
    path = os.path.join(base, APP_NAME)
    try:
        os.makedirs(path, exist_ok=True)
    except Exception:
        path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
        os.makedirs(path, exist_ok=True)
    return path


def _default_state():
    preset = PRESETS["行测"]
    return {
        "version": 3,
        "preset": "行测",
        "total_target_min": preset["total_min"],
        "modules": copy.deepcopy(preset["modules"]),
        "runs": [],
        "ui": {"theme": "light"},
        "focus": {"enabled": False, "whitelist": copy.deepcopy(DEFAULT_WHITELIST),
                  "blocked": 0},
    }


# 学霸模式默认白名单：只放系统外壳，避免开启后连任务栏都点不动。
DEFAULT_WHITELIST = [
    {"name": "资源管理器", "exe": "explorer.exe", "path": ""},
]


def _clean_focus(raw):
    focus = {"enabled": False, "whitelist": copy.deepcopy(DEFAULT_WHITELIST), "blocked": 0}
    if not isinstance(raw, dict):
        return focus
    focus["enabled"] = bool(raw.get("enabled", False))
    try:
        focus["blocked"] = max(0, int(raw.get("blocked", 0)))
    except Exception:
        focus["blocked"] = 0
    items = []
    for item in raw.get("whitelist", []) if isinstance(raw.get("whitelist"), list) else []:
        if not isinstance(item, dict):
            continue
        exe = os.path.basename(str(item.get("exe", "")).strip()).lower()
        if not exe or "/" in exe or "\\" in exe:
            continue
        name = str(item.get("name", "")).strip()[:40] or exe[:-4]
        path = str(item.get("path", ""))[:260]
        if any(i["exe"] == exe for i in items):
            continue
        items.append({"name": name, "exe": exe, "path": path})
        if len(items) >= 50:
            break
    focus["whitelist"] = items
    return focus


def _clean_modules(raw, fallback):
    modules = []
    if isinstance(raw, list):
        for item in raw:
            if not isinstance(item, dict):
                continue
            name = str(item.get("name", "")).strip()
            try:
                target = float(item.get("target_min", 10))
            except Exception:
                target = 10.0
            if not name:
                continue
            modules.append({"name": name[:16], "target_min": max(0.5, min(600.0, target))})
    if not modules:
        return copy.deepcopy(fallback)
    return modules[:16]


def _clean_runs(raw):
    runs = []
    if not isinstance(raw, list):
        return runs
    for r in raw:
        if not isinstance(r, dict):
            continue
        name = str(r.get("name", "")).strip()
        if not name:
            continue
        try:
            total = float(r.get("total", 0))
        except Exception:
            total = 0.0
        mods = []
        for m in r.get("modules", []) if isinstance(r.get("modules"), list) else []:
            if not isinstance(m, dict):
                continue
            mname = str(m.get("name", "")).strip()
            if not mname:
                continue
            try:
                sec = float(m.get("seconds", 0))
            except Exception:
                sec = 0.0
            try:
                target = float(m.get("target", 0))
            except Exception:
                target = 0.0
            score = m.get("score")
            if score in ("", None):
                score = None
            else:
                try:
                    score = max(0.0, min(2000.0, float(score)))
                except Exception:
                    score = None
            mod_rec = {"name": mname[:16], "seconds": max(0.0, sec),
                       "target": max(0.0, target), "score": score}
            for qk in ("q_count", "q_correct"):
                qv = m.get(qk)
                if qv not in ("", None):
                    try:
                        mod_rec[qk] = max(0, int(qv))
                    except Exception:
                        pass
            mods.append(mod_rec)
        runs.append({
            "id": str(r.get("id") or uuid.uuid4().hex),
            "name": name[:60],
            "preset": str(r.get("preset", ""))[:20],
            "date": str(r.get("date", ""))[:30],
            "created": r.get("created") or time.time(),
            "total": max(0.0, total),
            "modules": mods,
        })
    return runs


class Store:
    def __init__(self, path=None):
        self.dir = data_dir()
        self.path = path or os.path.join(self.dir, DATA_FILE)
        self.state = _default_state()
        self.load()

    # ---------------------------------------------------------- persistence
    def load(self):
        if not os.path.exists(self.path):
            return
        try:
            with open(self.path, "r", encoding="utf-8") as f:
                raw = json.load(f)
        except Exception:
            try:
                os.replace(self.path, self.path + ".broken")
            except Exception:
                pass
            return
        if not isinstance(raw, dict):
            return
        base = _default_state()
        self.state["preset"] = str(raw.get("preset", "行测"))[:20]
        try:
            total = float(raw.get("total_target_min", base["total_target_min"]))
        except Exception:
            total = base["total_target_min"]
        self.state["total_target_min"] = max(1.0, min(600.0, total))
        fallback = PRESETS.get(self.state["preset"], PRESETS["行测"])["modules"]
        self.state["modules"] = _clean_modules(raw.get("modules"), fallback)
        self.state["runs"] = _clean_runs(raw.get("runs"))
        self.state["focus"] = _clean_focus(raw.get("focus"))
        ui = raw.get("ui")
        self.state["ui"] = ui if isinstance(ui, dict) else {}

    def save(self):
        tmp = self.path + ".tmp"
        payload = dict(self.state)
        try:
            with open(tmp, "w", encoding="utf-8") as f:
                json.dump(payload, f, ensure_ascii=False, indent=1)
            os.replace(tmp, self.path)
        except Exception as exc:
            print("save failed:", exc)

    # ---------------------------------------------------------- modules
    def set_modules(self, modules, preset=None, total_min=None):
        self.state["modules"] = _clean_modules(modules, PRESETS["行测"]["modules"])
        if preset:
            self.state["preset"] = preset
        if total_min is not None:
            self.state["total_target_min"] = max(1.0, min(600.0, float(total_min)))
        self.save()

    def apply_preset(self, preset_name):
        preset = PRESETS[preset_name]
        self.state["preset"] = preset_name
        self.state["modules"] = copy.deepcopy(preset["modules"])
        self.state["total_target_min"] = preset["total_min"]
        self.save()

    # ---------------------------------------------------------- runs
    def add_run(self, run):
        cleaned = _clean_runs([run])
        if not cleaned:
            return None
        run = cleaned[0]
        self.state["runs"].append(run)
        self.save()
        return run

    def delete_run(self, run_id):
        self.state["runs"] = [r for r in self.state["runs"] if r["id"] != run_id]
        self.save()

    def rename_run(self, run_id, name):
        for r in self.state["runs"]:
            if r["id"] == run_id:
                r["name"] = str(name).strip()[:60]
        self.save()

    def update_run_modules(self, run_id, modules):
        """Replace the per-module times/scores of a saved run.

        The total is always recomputed from the module times, so an edited
        record cannot drift away from its breakdown.
        """
        run = self.get_run(run_id)
        if not run:
            return None
        scores = []
        new_modules = []
        for old, item in zip(run["modules"], modules):
            try:
                seconds = max(0.0, float(item.get("seconds", old.get("seconds", 0))))
            except Exception:
                seconds = max(0.0, float(old.get("seconds", 0)))
            raw_score = item.get("score")
            if raw_score in ("", None):
                score = None
            else:
                try:
                    score = max(0.0, min(2000.0, float(raw_score)))
                except Exception:
                    score = old.get("score")
            scores.append(score)
            mod_rec = {
                "name": old["name"],
                "seconds": round(seconds, 1),
                "target": old.get("target", 0),
                "score": score,
            }
            for qk in ("q_count", "q_correct"):
                qv = item.get(qk, old.get(qk))
                if qv not in ("", None):
                    try:
                        mod_rec[qk] = max(0, int(qv))
                    except Exception:
                        pass
            new_modules.append(mod_rec)
        if not new_modules:
            return run
        run["modules"] = new_modules
        run["total"] = round(sum(m["seconds"] for m in new_modules), 1)
        self.save()
        return run

    def clear_runs(self):
        self.state["runs"] = []
        self.save()

    # ---------------------------------------------------------- focus mode
    def focus(self):
        return self.state.setdefault("focus", _clean_focus(None))

    def save_focus(self, enabled=None, whitelist=None, blocked=None):
        focus = self.focus()
        if enabled is not None:
            focus["enabled"] = bool(enabled)
        if whitelist is not None:
            focus["whitelist"] = _clean_focus({"whitelist": whitelist})["whitelist"]
        if blocked is not None:
            focus["blocked"] = max(0, int(blocked))
        self.save()
        return focus

    def reset_whitelist(self):
        return self.save_focus(whitelist=copy.deepcopy(DEFAULT_WHITELIST), blocked=0)

    def get_run(self, run_id):
        for r in self.state["runs"]:
            if r["id"] == run_id:
                return r
        return None

    def runs(self):
        return sorted(self.state["runs"], key=lambda r: float(r.get("created") or 0))

    def next_suite_name(self, preset):
        return f"第 {len(self.state['runs']) + 1} 套 · {preset}"

    # ---------------------------------------------------------- export
    def export_csv(self, path):
        runs = self.runs()
        names = []
        for r in runs:
            for m in r["modules"]:
                if m["name"] not in names:
                    names.append(m["name"])
        headers = (["序号", "套题名称", "试卷类型", "日期", "总用时", "总用时(秒)", "总分"]
                   + [f"{n}用时(秒)" for n in names]
                   + [f"{n}得分" for n in names])
        with open(path, "w", encoding="utf-8-sig", newline="") as f:
            w = csv.writer(f)
            w.writerow(headers)
            for i, r in enumerate(runs, 1):
                score = score_total(r)
                row = [i, r["name"], r["preset"], r["date"], fmt_seconds(r["total"]),
                       round(r["total"], 1), "" if score is None else round(score, 1)]
                by_name = {m["name"]: m for m in r["modules"]}
                for n in names:
                    row.append("" if n not in by_name else round(by_name[n]["seconds"], 1))
                for n in names:
                    val = by_name.get(n, {}).get("score")
                    row.append("" if val is None else round(float(val), 1))
                w.writerow(row)
        return path


def score_total(run):
    """Sum the scores that were actually entered for a run."""
    if not run:
        return None
    values = [m.get("score") for m in run.get("modules", [])]
    values = [float(v) for v in values if v not in (None, "")]
    return round(sum(values), 1) if values else None


def fmt_score(value):
    if value is None:
        return "—"
    value = float(value)
    return f"{value:.0f}" if abs(value - round(value)) < 0.05 else f"{value:.1f}"


def fmt_seconds(seconds):
    seconds = int(round(max(0.0, seconds)))
    h, rem = divmod(seconds, 3600)
    m, s = divmod(rem, 60)
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m:02d}:{s:02d}"
