"""Smoke test: storage round-trip plus timer / settings flows without user input."""
import os
import shutil
import sys
import tempfile
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "source"))

tmp = tempfile.mkdtemp(prefix="gkt_selftest_")
os.environ["GKT_DATA_DIR"] = tmp
os.environ["GKT_PAGE"] = "timer"

failures = []


def check(cond, msg):
    if cond:
        print("  ok  -", msg)
    else:
        print("  FAIL-", msg)
        failures.append(msg)


from store import PRESETS, Store, fmt_seconds, score_total

print("storage tests")
store = Store()
for i in range(3):
    store.add_run({
        "name": f"测试第{i + 1}套",
        "preset": "行测",
        "date": "2026-11-20 20:00",
        "created": time.time() + i,
        "total": 7200 + i * 30,
        "modules": [
            {"name": "常识判断", "seconds": 480, "target": 480},
            {"name": "言语理解", "seconds": 1900 + i, "target": 1980},
        ],
    })
check(len(store.runs()) == 3, "added 3 runs")
check(store.runs()[0]["name"] == "测试第1套", "chronological order")
# scores are optional and editable; total is recomputed from the module times
updated = store.update_run_modules(store.runs()[0]["id"], [
    {"seconds": 500, "score": 12},
    {"seconds": 1800, "score": 30},
])
check(updated["total"] == 2300, "edited module times recompute total")
check(score_total(updated) == 42, "scores sum to a run total")
store.rename_run(store.runs()[0]["id"], "改名成功")
check(store.runs()[0]["name"] == "改名成功", "rename persists")
store2 = Store()
check(len(store2.runs()) == 3, "reload keeps runs")
check(store2.runs()[0]["name"] == "改名成功", "reload keeps rename")
check(score_total(store2.runs()[0]) == 42, "reload keeps scores")
csv_path = os.path.join(tmp, "out.csv")
store2.export_csv(csv_path)
with open(csv_path, "r", encoding="utf-8-sig") as f:
    head = f.readline().strip()
check("套题名称" in head and "常识判断" in head and "得分" in head,
      "csv header has names, times and scores")
check(fmt_seconds(3661) == "1:01:01", "time formatting")

print("ui smoke")
from gk_timer import App
import theme as theme_mod

app = App()
app.withdraw()
tp = app.timer_page
sp = app.settings_page
rp = app.records_page
app.update()

check(app.theme_mode == "dark" and theme_mod.MODE == "dark", "starts in dark theme")
app.toggle_theme()
app.update()
check(app.theme_mode == "light" and theme_mod.MODE == "light", "switch to light theme")
check(app.cget("bg") == theme_mod.LIGHT["BG"], "root repainted for day theme")
app.toggle_theme()
app.update()
check(app.theme_mode == "dark" and app.cget("bg") == theme_mod.DARK["BG"], "switch back to dark")

tp.start()
time.sleep(2.0)
app.update()
check(tp.total >= 1.9, f"timer runs ({tp.total:.2f}s)")
first_total = tp.total
tp.pause()
time.sleep(0.4)
app.update()
check(abs(tp.total - first_total) < 0.05, "pause freezes total")
tp.resume()
time.sleep(1.2)
app.update()
tp.next_module()
time.sleep(0.4)
app.update()
check(tp.active == 1, "next module switches to 2nd")
check(tp.total >= 3.3, "total keeps accumulating")
before = len(app.store.runs())
tp.finish()
app.update()
check(len(app.store.runs()) == before + 1, "finish saved new run")
check(app.store.runs()[-1]["modules"][0]["seconds"] > 0, "module seconds recorded")
check(app._page == "records", "jumped to records page")
check(tp.total == 0 and tp.modules[0]["seconds"] == 0, "timer reset after save")

# a too-short run must not be saved, nor silently stop the timer
tp.start()
time.sleep(2.0)
app.update()
before = len(app.store.runs())
tp.finish()
app.update()
check(len(app.store.runs()) == before, "short run not saved")
check(tp.running and tp.total >= 1.9, "short finish keeps timer running")
tp._reset_state(keep_name=False, silent=True)
tp._refresh(force=True)

# starting is still locked to module 1, but a click can jump once running
tp.switch_module(2, quiet=True)
check(tp.active == 0, "cannot switch subjects before the clock starts")
tp.start()
check(tp.active == 0 and tp.total == 0, "start always begins at module 1")
time.sleep(3.3)
app.update()
check(tp.running and tp.total >= 3.2, "sequential timer runs")
before_total = tp.total
app.toggle_theme()
app.update()
check(tp.running and tp.active == 0 and tp.total >= before_total,
      "theme switch keeps running timer on module 1")
app.toggle_theme()
app.update()
tp.switch_module(4, quiet=True)
app.update()
check(tp.active == 4, "clicking a subject row jumps straight to it")
check(tp.modules[0]["seconds"] >= 3.0, "the module we left keeps its elapsed time")
check(tp.running and tp.total > 0, "jump keeps the clock running")
time.sleep(1.2)
app.update()
check(tp.modules[4]["seconds"] > 1.0, "time accrues on the clicked module")
before = len(app.store.runs())
tp.finish()
app.update()
check(len(app.store.runs()) == before + 1, "sequential run saved")
last = app.store.runs()[-1]
check(last["modules"][0]["seconds"] > 0 and last["modules"][4]["seconds"] > 0
      and last["modules"][1]["seconds"] == 0,
      "only visited modules carry elapsed time")

# clicking the name field selects the whole default name for quick overwrite
app.deiconify()
app.update()
tp.name_entry.entry.focus_force()
app.update()
check(tp.name_entry.entry.selection_present(), "name field selects all on focus")
app.withdraw()

app.show_page("settings")
sp.sync_from_store()
sp.total_entry.set("130")
sp.save()
app.update()
check(app.store.state["total_target_min"] == 130, "settings save updates total")
check(tp.total_target == 130 * 60, "timer template refreshed")

tp._preset_changed(1)
app.update()
check(len(tp.modules) == 5, "switched to shenlun preset (5 modules)")
check(tp.total_target == 150 * 60, "shenlun total 150 min")
check(app.store.state["preset"] == "申论", "preset persisted")
tp._preset_changed(0)
app.update()
check(len(tp.modules) == 6, "switched back to xingce")

app.show_page("records")
app.update()
rp.refresh(select_id=app.store.runs()[-1]["id"])
app.update()
check(rp.selected_id == app.store.runs()[-1]["id"], "records page selects latest")

# per-module scores are editable on a saved run and drive a score-mode chart
last_run = app.store.runs()[-1]
score_rows = [{"seconds": m["seconds"], "score": i * 4} for i, m in enumerate(last_run["modules"])]
edited = app.store.update_run_modules(last_run["id"], score_rows)
app.update()
check(score_total(edited) == 2 * len(last_run["modules"]) * (len(last_run["modules"]) - 1),
      "records editor scores persist and sum")
rp.refresh(select_id=last_run["id"])
rp.metric_seg.set_index(1, notify=True)
app.update()
check(rp.chart.metric == "score", "chart switches to score mode")
rp.metric_seg.set_index(0, notify=True)
app.update()
check(rp.chart.metric == "time", "chart switches back to time mode")

# rows accept clicks (jump), but never drag: no grip, no reorder API
app.deiconify()
app.show_page("timer")
app.update()
check(tp.module_rows[0].interactive is True, "timer module rows accept clicks")
check(tp.module_rows[0].show_grip is False and tp.module_rows[0].on_drag_end is None,
      "timer module rows cannot be dragged")
check(not hasattr(tp, "move_module") and not hasattr(tp, "drag_module"),
      "timer page has no reorder API")
check(not hasattr(app, "_key_digit"), "number keys cannot jump modules")

# settings can still reorder explicitly with the up/down helpers (no drag)
app.show_page("settings")
sp.sync_from_store()
app.update()
first_edit = sp.rows[0].name_entry.get()
sp.move(0, 1)
app.update()
check(sp.rows[1].name_entry.get() == first_edit, "settings arrow moves a row down")
sp.move(1, -1)
app.update()
check(sp.rows[0].name_entry.get() == first_edit, "settings arrow moves it back")

# 公安 template: one whole-paper module, no segment controls
app.deiconify()
app.show_page("timer")
app.update()
tp._preset_changed(2)
app.update()
check(tp.preset_seg.index == 2 and app.store.state["preset"] == "公安",
      "switch to the 公安 template")
check(len(tp.modules) == 1 and tp.modules[0]["name"] == "公安专业科目",
      "公安 template has a single module")
check(tp.total_target == 120 * 60, "公安 target is 120 min")
check(tp.mod_head_label.cget("text") == "整体计时", "公安 module card says 整体计时")
check(tp.dist_head_label.cget("text") == "整体用时", "公安 side card says 整体用时")
check(tp.btn_next.winfo_ismapped() == 0, "公安 hides the next-module button")
check(tp.seg_hint.cget("text").startswith("未开始 · 整卷一次计时"), "公安 idle hint")

app.show_page("settings")
sp.sync_from_store()
app.update()
check(sp.btn_add.enabled is False, "公安 disables adding modules")
before_rows = len(sp.rows)
sp.add_module()
app.update()
check(len(sp.rows) == before_rows, "add_module refuses on 公安 template")

# run one whole-paper set and save it
app.show_page("timer")
app.update()
tp.start()
time.sleep(3.4)
app.update()
check(tp.total >= 3.0, "公安 whole-paper timer runs")
check(tp.modules[0]["seconds"] >= 3.0, "公安 module time follows the clock")
before_runs = len(app.store.runs())
tp.finish()
app.update()
check(len(app.store.runs()) == before_runs + 1, "公安 run saved")
police = app.store.runs()[-1]
check(police["preset"] == "公安", "run records the 公安 preset")
check(len(police["modules"]) == 1, "公安 run has one module row")
check(police["name"].endswith("· 公安"), "公安 run name uses the preset")
check(abs(police["modules"][0]["seconds"] - police["total"]) <= 0.2,
      "one module time equals the total")

# score entry + filters + single-series chart
edited = app.store.update_run_modules(police["id"], [{"seconds": police["total"], "score": 78}])
check(score_total(edited) == 78, "公安 score saved")
rp.refresh(select_id=police["id"])
rp.filter_seg.set_index(3, notify=True)
app.update()
check(len(rp._filtered) == 1 and rp._filtered[0]["id"] == police["id"],
      "公安 filter shows only 公安 runs")
check(len(rp.chart.series) == 1, "公安 time chart has no segment series")
rp.metric_seg.set_index(1, notify=True)
app.update()
check(rp.chart.metric == "score" and len(rp.chart.series) == 1,
      "公安 score chart has no segment series")
check("1 套有分" in rp.stats_label.cget("text"), "公安 score stats show one scored set")
rp.metric_seg.set_index(0, notify=True)
rp.filter_seg.set_index(0, notify=True)
app.update()

# switching back keeps the three presets working
if tp.total > 0 and not tp.saved:
    tp._reset_state(keep_name=False, silent=True)
tp._preset_changed(0)
app.update()
check(len(tp.modules) == 6 and tp.btn_next.winfo_ismapped() == 1,
      "back to 行测 restores module rows and the next button")

# ---------------------------------------------------------------- 学霸模式
app.show_page("focus")
app.update()
fp = app.focus_page
check(app.store.focus()["enabled"] is False, "focus mode is off by default")
check(fp.toggle.value is False, "focus switch starts off")
check(any(i["exe"] == "explorer.exe" for i in app.store.focus()["whitelist"]),
      "default whitelist keeps the shell")

fp.toggle.set(True, notify=True)
app.update()
check(app.store.focus()["enabled"] is True, "turning the switch on persists")
check(app.focus_guard.active is False, "an idle timer stays unlocked")

tp.start()
app.update()
check(app.focus_guard.active is True, "starting the clock locks the screen")
check("锁定中" in tp.focus_chip.cget("text"), "timer page shows the lock state")
tp.pause()
app.update()
check(app.focus_guard.active is False, "pause releases the lock")
tp.resume()
app.update()
check(app.focus_guard.active is True, "resume locks again")

fp.store.save_focus(whitelist=[{"name": "记事本", "exe": "notepad.exe", "path": ""}])
fp.refresh()
app.update()
check("notepad.exe" in app.focus_guard.allowed(), "whitelist entries are honoured")
check(app.focus_guard.allowed().isdisjoint({"chrome.exe", "steam.exe"}),
      "unknown apps stay blocked")
whl_rows = [w for w in fp.rows_box.winfo_children() if hasattr(w, "pack_propagate")]
check(len([r for r in whl_rows if r.winfo_height() > 1]) >= 1, "whitelist row rendered")

tp._stop()
app.update()
check(app.focus_guard.active is False, "stopping the clock releases the lock")
fp.toggle.set(False, notify=True)
app.update()
check(app.store.focus()["enabled"] is False, "turning it off persists")

from store import Store as _Store
reloaded = _Store()
check(reloaded.focus()["enabled"] is False
      and any(i["exe"] == "notepad.exe" for i in reloaded.focus()["whitelist"]),
      "focus settings survive a reload")
check(reloaded.state["version"] == 3, "store version bumped for focus mode")
app.withdraw()

app.destroy()

print()
if failures:
    print(f"FAILED {len(failures)} checks")
    sys.exit(1)
print("ALL CHECKS PASSED")
shutil.rmtree(tmp, ignore_errors=True)
