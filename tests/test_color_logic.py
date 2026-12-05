"""Unit and GUI behavior tests for ColorCycle."""

from __future__ import annotations

import tkinter as tk
import unittest

from color_cycle_app import ColorCycleApp
from color_logic import (
    contrasting_text_color,
    hsl_to_rgb,
    parse_hex_component,
    rgb_to_hex,
    rgb_to_hsl,
    step_hsl,
    step_rgb,
    validate_hex_component,
    validate_increment,
    validate_int_range,
    validate_interval,
)


class TestColorLogic(unittest.TestCase):
    def test_validate_hex_component_valid(self) -> None:
        for val in ("00", "ff", "A9", "0", "F"):
            ok, msg = validate_hex_component(val, "Red")
            self.assertTrue(ok, msg)
            self.assertEqual(msg, "")

    def test_validate_hex_component_invalid_non_hex(self) -> None:
        for bad in ("GG", "1Z", "xy", "-1", "#A"):
            ok, msg = validate_hex_component(bad, "Red")
            self.assertFalse(ok)
            self.assertIn("non-hexadecimal", msg)

    def test_validate_hex_component_length_and_empty(self) -> None:
        ok, msg = validate_hex_component("", "Blue")
        self.assertFalse(ok)
        self.assertIn("empty", msg)

        ok, msg = validate_hex_component("ABC", "Green")
        self.assertFalse(ok)
        self.assertIn("at most 2", msg)

    def test_parse_hex_component(self) -> None:
        self.assertEqual(parse_hex_component("00"), 0)
        self.assertEqual(parse_hex_component("ff"), 255)
        self.assertEqual(parse_hex_component("1a"), 26)

    def test_validate_int_range_increment_and_interval(self) -> None:
        self.assertTrue(validate_int_range("180", 0, 359, "Hue")[0])
        self.assertFalse(validate_int_range("360", 0, 359, "Hue")[0])
        self.assertTrue(validate_increment("-15", "Red")[0])
        self.assertFalse(validate_increment("1.5", "Red")[0])
        self.assertTrue(validate_interval("0.25")[0])
        self.assertFalse(validate_interval("0.001")[0])
        self.assertFalse(validate_interval("abc")[0])

    def test_rgb_to_hex_and_step_rgb_wraps(self) -> None:
        self.assertEqual(rgb_to_hex(10, 255, 0), "#0AFF00")
        self.assertEqual(step_rgb(250, 2, 128, 10, -5, 0), (4, 253, 128))

    def test_hsl_roundtrip_and_step_hsl(self) -> None:
        r, g, b = hsl_to_rgb(0, 100, 50)
        self.assertEqual((r, g, b), (255, 0, 0))
        self.assertEqual(rgb_to_hsl(255, 0, 0), (0, 100, 50))
        self.assertEqual(step_hsl(355, 98, 100, 10, 5, 2), (5, 2, 1))

    def test_contrasting_text_color(self) -> None:
        self.assertEqual(contrasting_text_color(0, 0, 0), "#FFFFFF")
        self.assertEqual(contrasting_text_color(255, 255, 255), "#000000")


class TestColorCycleApp(unittest.TestCase):
    def setUp(self) -> None:
        try:
            self.root = tk.Tk()
        except tk.TclError as exc:
            self.skipTest(f"Tk display unavailable: {exc}")
        self.root.withdraw()
        self.app = ColorCycleApp(self.root, show_dialogs=False)

    def tearDown(self) -> None:
        if hasattr(self, "app") and self.app.is_running:
            self.app.stop_cycle()
        if hasattr(self, "root"):
            self.root.destroy()

    def test_initial_state_and_non_hex_warning(self) -> None:
        self.assertEqual(self.app.toggle_button.cget("text"), "Start")
        self.assertEqual(self.app.color_box.cget("bg"), "#000000")

        self.app.comp_vars[0].set("ZZ")
        self.assertIn("non-hexadecimal", self.app.warning_var.get())

        self.app.toggle_cycle()
        self.assertFalse(self.app.is_running)
        self.assertEqual(self.app.toggle_button.cget("text"), "Start")

    def test_start_stop_locks_inputs_and_steps_color(self) -> None:
        self.app.comp_vars[0].set("10")
        self.app.comp_vars[1].set("20")
        self.app.comp_vars[2].set("30")
        self.app.inc_vars[0].set("5")
        self.app.inc_vars[1].set("10")
        self.app.inc_vars[2].set("15")
        self.app.interval_var.set("0.5")

        self.app.toggle_cycle()
        self.assertTrue(self.app.is_running)
        self.assertEqual(self.app.interval_ms, 500)
        self.assertEqual(self.app.toggle_button.cget("text"), "Stop")
        for entry in self.app.comp_entries + self.app.inc_entries:
            self.assertEqual(str(entry.cget("state")), "disabled")
        self.assertEqual(str(self.app.interval_entry.cget("state")), "disabled")

        self.app.step_once()
        self.assertEqual(self.app.color_box.cget("bg"), "#152A3F")
        self.assertEqual(self.app.hex_readout.cget("text"), "#152A3F")

        self.app.toggle_cycle()
        self.assertFalse(self.app.is_running)
        self.assertEqual(self.app.toggle_button.cget("text"), "Start")
        for entry in self.app.comp_entries + self.app.inc_entries:
            self.assertEqual(str(entry.cget("state")), "normal")

    def test_hsl_format_switching_and_step(self) -> None:
        self.app.comp_vars[0].set("FF")
        self.app.comp_vars[1].set("00")
        self.app.comp_vars[2].set("00")
        self.app.format_var.set("HSL")
        self.app._on_format_change()

        self.assertEqual([v.get() for v in self.app.comp_vars], ["0", "100", "50"])
        self.app.inc_vars[0].set("120")
        self.app.inc_vars[1].set("0")
        self.app.inc_vars[2].set("0")
        self.app.start_cycle()
        self.app.step_once()
        self.assertEqual(self.app.color_box.cget("bg"), "#00FF00")


if __name__ == "__main__":
    unittest.main()
