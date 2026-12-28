import unittest
from unittest.mock import call, patch

import blank


@patch("blank.keyboard", return_value=None)
class DisplayTest(unittest.TestCase):
    @patch("blank.time.sleep")
    @patch("blank.display")
    @patch("blank.lit", side_effect=[False, True])
    def test_wake(self, lit, display, sleep, keyboard):
        blank.blank()
        self.assertEqual(display.call_args_list, [call("off"), call("on")])

    @patch("blank.time.sleep")
    @patch("blank.display")
    @patch("blank.lit", side_effect=OSError)
    def test_recover(self, lit, display, sleep, keyboard):
        with self.assertRaises(OSError):
            blank.blank()
        display.assert_called_with("on")


class KeyboardTest(unittest.TestCase):
    @patch("blank.fcntl.ioctl")
    def test_temporary_only(self, ioctl):
        device = object()
        blank.lights(device, False)
        blank.lights(device, True)
        reports = [c.args[2] for c in ioctl.call_args_list]
        self.assertTrue(all(len(r) == 64 for r in reports))
        self.assertEqual([r[1] for r in reports if r[0] == 2], [1, 2, 176])

    @patch("blank.time.sleep")
    @patch("blank.display")
    @patch("blank.keyboard")
    @patch("blank.packet")
    def test_restore_on_error(self, packet, keyboard, display, sleep):
        display.side_effect = [OSError(), None]
        with self.assertRaises(OSError):
            blank.blank()
        packet.assert_called_with(keyboard.return_value, 176)
        keyboard.return_value.close.assert_called_once()
