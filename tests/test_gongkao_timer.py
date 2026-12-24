import os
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
        import tkinter as tk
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
