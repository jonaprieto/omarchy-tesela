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
                        self.assertEqual(focus.read(focus.status, {}), {"level":30,"end":0,"hover":False,"vimKeys":False})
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
