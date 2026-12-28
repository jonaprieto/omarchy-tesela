import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import focus


class ZenTest(unittest.TestCase):
    def test_sessions(self):
        for prior in ("on", "off"):
            for event in ("pause", "stop", "expire", "replace"):
                with self.subTest(event=event, prior=prior), tempfile.TemporaryDirectory() as d:
                    root = Path(d)
                    with patch.multiple(focus, timer=root/"timer", status=root/"status",
                                        prefs=root/"prefs"), patch.object(focus, "run") as run:
                        run.side_effect = lambda *a: {"list":"jonaprieto.timer enabled",
                            "isDnd":prior}.get(a[-1], a[-1])
                        focus.update("30")
                        self.assertEqual(focus.update("start"), "watch")
                        data = focus.read(focus.timer, {})
                        self.assertEqual(data["totalMs"], 1500000)
                        self.assertEqual(focus.update("tick"), "active")
                        if event == "pause":
                            data.update(endsAt=0, pausedMs=3000)
                        if event == "replace":
                            data.update(endsAt=data["endsAt"]+999)
                        focus.write(focus.timer, data)
                        with patch("time.time", return_value=1e11 if event=="expire" else 1):
                            self.assertEqual(focus.update("stop" if event=="stop" else "tick"), "idle")
                        self.assertEqual(focus.read(focus.status, {}), {"level":30,"end":0,"hover":False,"vimKeys":False,"completed":int(event=="expire")})
                        self.assertEqual([c.args[-1] for c in run.call_args_list if "setDnd" in c.args],
                                         [] if prior=="on" else ["on","off"])
                        if event in ("pause","replace"):
                            self.assertEqual(focus.read(focus.timer, {}), data)
                            self.assertEqual(focus.update("start"), "busy")

    @patch.object(focus, "has_focus_keys", return_value=True)
    def test_pointer_policy(self, keys):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            with patch.multiple(focus, timer=root/"timer", status=root/"status",
                                prefs=root/"prefs", hover_pref=root/"hover"), patch.object(focus, "run") as run:
                run.return_value = '{"int":1}'
                focus.update("sync")
                self.assertFalse(focus.hover_pref.exists())
                self.assertTrue(focus.read(focus.status, {})["hover"])
                for action, expected in [("hover-off", False), ("sync", False),
                                         ("hover-on", True), ("sync", True)]:
                    run.reset_mock()
                    focus.update(action)
                    self.assertIs(focus.read(focus.status, {})["hover"], expected)
                    config = run.call_args_list[0].args[-1]
                    self.assertIn("follow_mouse = " + str(int(expected)), config)
                    self.assertIn("float_switch_override_focus = " + str(int(expected)), config)

    def test_cleared_timer_and_retries(self):
        import os
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            with patch.multiple(focus, timer=root/"timer", status=root/"status",
                                prefs=root/"prefs"), patch.object(focus, "run"):
                for end, offset, expected in [(10000, 1, 1), (20000, -1, 1), (30000, 0, 2)]:
                    focus.write(focus.timer, dict(endsAt=0, pausedMs=0, totalMs=0))
                    stamp = (end + offset) * 1000000
                    os.utime(focus.timer, ns=(stamp, stamp))
                    for _ in range(2):
                        focus.write(focus.status, dict(end=end, prior="on"))
                        focus.update("tick")
                        self.assertEqual(focus.read(focus.status, {})["completed"], expected)
                focus.status.unlink()
                focus.update("15")
                self.assertEqual(focus.read(focus.status, {})["completed"], 2)
