import ast
import importlib.util
import re
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "source"))

import store as gk_store  # noqa: E402
import focus_guard as fg_mod  # noqa: E402


class TestGongkaoTimerV2(unittest.TestCase):
    def test_store_v3_and_module_efficiency_fields(self):
        raw_runs = [
            {
                "id": "r1",
                "name": "第 1 套 · 行测",
                "preset": "行测",
                "date": "2026-12-24 09:00",
                "total": 3600,
                "modules": [
                    {"name": "资料分析", "seconds": 1500, "target": 1620, "score": 18, "q_count": 20, "q_correct": 18},
                    {"name": "常识判断", "seconds": 480, "target": 480, "score": None},
                ],
            }
        ]
        cleaned = gk_store._clean_runs(raw_runs)
        self.assertEqual(len(cleaned), 1)
        m0, m1 = cleaned[0]["modules"]
        self.assertEqual(m0["q_count"], 20)
        self.assertEqual(m0["q_correct"], 18)
        self.assertNotIn("q_count", m1)

    def test_store_add_run_blank_name_guard(self):
        with tempfile.TemporaryDirectory() as td:
            st = gk_store.Store(path=str(Path(td) / "data.json"))
            res = st.add_run({"name": "   ", "preset": "行测", "total": 100, "modules": []})
            self.assertIsNone(res)
            self.assertEqual(st.runs(), [])
            valid = st.add_run({"name": "第 1 套 · 行测", "preset": "行测", "total": 100, "modules": []})
            self.assertIsNotNone(valid)
            self.assertEqual(len(st.runs()), 1)

    def test_store_update_run_modules_preserves_q_fields(self):
        with tempfile.TemporaryDirectory() as td:
            st = gk_store.Store(path=str(Path(td) / "data.json"))
            run = st.add_run({
                "id": "r-eff",
                "name": "第 1 套 · 行测",
                "preset": "行测",
                "date": "2026-12-29 09:00",
                "total": 1500,
                "modules": [
                    {"name": "资料分析", "seconds": 1500, "target": 1620, "score": 16, "q_count": 20, "q_correct": 16},
                    {"name": "常识判断", "seconds": 480, "target": 480, "score": None},
                ],
            })
            updated = st.update_run_modules(run["id"], [
                {"seconds": 1400, "score": 18},
                {"seconds": 450, "score": 10},
            ])
            self.assertIsNotNone(updated)
            m0, m1 = updated["modules"]
            self.assertEqual(m0["seconds"], 1400.0)
            self.assertEqual(m0["score"], 18.0)
            self.assertEqual(m0["q_count"], 20)
            self.assertEqual(m0["q_correct"], 16)
            self.assertNotIn("q_count", m1)
            self.assertEqual(updated["total"], 1850.0)

    def test_focus_guard_preserves_blocked_on_resume(self):
        fake_app = MagicMock()
        fake_app.store.focus.return_value = {"enabled": True, "whitelist": [], "blocked": 5}
        fake_app.timer_page.running = True
        fake_app.after.return_value = "job1"

        guard = fg_mod.FocusGuard(fake_app)
        guard._u = MagicMock()  # simulate Windows user32 present

        guard.start(reset=True)
        self.assertTrue(guard.active)
        self.assertEqual(guard.blocked, 0)

        guard.blocked = 3
        guard._dirty = True
        guard.stop(keep_stats=True)
        self.assertFalse(guard.active)
        self.assertEqual(guard.blocked, 3)

        # Resume must NOT reset blocked count
        guard.start()
        self.assertEqual(guard.blocked, 3)

        # New session reset MUST clear blocked count
        guard.stop(keep_stats=False)
        guard.start(reset=True)
        self.assertEqual(guard.blocked, 0)

    def test_focus_guard_no_double_counting_across_pause_resume(self):
        with tempfile.TemporaryDirectory() as td:
            st = gk_store.Store(path=str(Path(td) / "data.json"))
            st.save_focus(enabled=True, blocked=5)
            fake_app = MagicMock()
            fake_app.store = st
            fake_app.timer_page.running = True
            fake_app.after.return_value = "job1"

            guard = fg_mod.FocusGuard(fake_app)
            guard._u = MagicMock()

            guard.start(reset=True)
            guard.blocked = 3
            guard._dirty = True
            guard.stop(keep_stats=True)
            self.assertEqual(st.focus()["blocked"], 8)

            # Resume without new blocks: stopping again must not re-add 3
            guard.start()
            guard.stop(keep_stats=True)
            self.assertEqual(st.focus()["blocked"], 8)

            # Resume with 2 more blocks: only delta (+2) should be added
            guard.start()
            guard.blocked = 5
            guard._dirty = True
            guard.stop(keep_stats=True)
            self.assertEqual(st.focus()["blocked"], 10)

            # Reset session clears both session counters
            guard.stop(keep_stats=False)
            self.assertEqual(guard.blocked, 0)
            self.assertEqual(guard._flushed_blocked, 0)

    def test_weekday_mapping_matches_python_tm_wday(self):
        # Extract _weekday_char directly from source so test runs without Tk display
        src = (ROOT / "source" / "gk_timer.py").read_text(encoding="utf-8")
        tree = ast.parse(src)
        fn_node = next(
            (n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "_weekday_char"),
            None,
        )
        self.assertIsNotNone(fn_node, "_weekday_char helper missing in gk_timer.py")
        ns = {}
        exec(compile(ast.Module(body=[fn_node], type_ignores=[]), "gk_timer.py", "exec"), ns)
        fn = ns["_weekday_char"]
        expected = ["一", "二", "三", "四", "五", "六", "日"]
        self.assertEqual([fn(i) for i in range(7)], expected)

    def test_build_web_syncs_sw_js(self):
        spec = importlib.util.spec_from_file_location("build_web", ROOT / "tools" / "build_web.py")
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        mod.main()
        web_sw = (ROOT / "webapp" / "sw.js").read_bytes()
        root_sw = (ROOT / "sw.js").read_bytes()
        self.assertEqual(web_sw, root_sw)
        self.assertIn(b"ignoreSearch: true", root_sw)
        self.assertNotIn(b"orientation", (ROOT / "manifest.webmanifest").read_bytes())

    def test_geometry_regex_handles_negative_y_and_clamps(self):
        pat = re.compile(r"^(\d+)x(\d+)\+(-?\d+)\+(-?\d+)$")
        m = pat.match("1280x820+100+-50")
        self.assertIsNotNone(m)
        ww, hh, gx, gy = [int(v) for v in m.groups()]
        sw, sh = 1920, 1080
        gx = max(0, min(gx, max(0, sw - ww)))
        gy = max(0, min(gy, max(0, sh - hh)))
        self.assertEqual((ww, hh, gx, gy), (1280, 820, 100, 0))

    def test_scrollframe_destroy_safety(self):
        try:
            import tkinter as tk
        except ImportError:
            self.skipTest("tkinter unavailable")
        import widgets

        try:
            root = tk.Tk()
        except tk.TclError:
            self.skipTest("Tk display unavailable")
        root.withdraw()
        try:
            sf = widgets.ScrollFrame(root)
            sf.destroy()
            # Firing _wheel after destroy must not raise TclError
            evt = MagicMock(x_root=10, y_root=10, delta=120)
            sf._wheel(evt)
        finally:
            root.destroy()


if __name__ == "__main__":
    unittest.main()
