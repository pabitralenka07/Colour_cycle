"""Tkinter GUI application for ColorCycle."""

from __future__ import annotations

import tkinter as tk
from tkinter import messagebox, ttk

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


class ColorCycleApp:
    """Interactive desktop GUI that cycles a color box by component increments."""

    def __init__(self, root: tk.Tk, *, show_dialogs: bool = True) -> None:
        self.root = root
        self.show_dialogs = show_dialogs
        self.root.title("ColorCycle")
        self.root.resizable(False, False)

        self.is_running: bool = False
        self._after_id: str | None = None
        self._suppress_trace: bool = False

        # Current live color state (either RGB 0..255 or HSL H:0..359, S:0..100, L:0..100)
        self.current_values: tuple[int, int, int] = (0, 0, 0)
        self.increments: tuple[int, int, int] = (8, 4, 2)
        self.interval_ms: int = 250

        # Tk variables
        self.format_var = tk.StringVar(value="RGB")
        self.comp_vars = [
            tk.StringVar(value="00"),
            tk.StringVar(value="00"),
            tk.StringVar(value="00"),
        ]
        self.inc_vars = [
            tk.StringVar(value="8"),
            tk.StringVar(value="4"),
            tk.StringVar(value="2"),
        ]
        self.interval_var = tk.StringVar(value="0.25")
        self.warning_var = tk.StringVar(value="")

        self.comp_labels: list[ttk.Label] = []
        self.comp_entries: list[tk.Entry] = []
        self.inc_entries: list[tk.Entry] = []
        self.format_radios: list[ttk.Radiobutton] = []

        self._build_ui()
        self._bind_traces()
        self._apply_starting_color_from_inputs()

    def _build_ui(self) -> None:
        outer = ttk.Frame(self.root, padding=16)
        outer.grid(row=0, column=0, sticky="nsew")

        # Title / subtitle
        ttk.Label(
            outer,
            text="ColorCycle",
            font=("TkDefaultFont", 16, "bold"),
        ).grid(row=0, column=0, columnspan=3, sticky="w")
        ttk.Label(
            outer,
            text="Explore how incremental color changes affect an RGB or HSL fill over time.",
        ).grid(row=1, column=0, columnspan=3, sticky="w", pady=(2, 12))

        # Color display box
        self.color_box = tk.Frame(
            outer,
            width=420,
            height=170,
            bg="#000000",
            highlightthickness=2,
            highlightbackground="#444444",
        )
        self.color_box.grid(row=2, column=0, columnspan=3, sticky="ew", pady=(0, 12))
        self.color_box.grid_propagate(False)
        self.color_box.columnconfigure(0, weight=1)
        self.color_box.rowconfigure(0, weight=1)

        box_inner = tk.Frame(self.color_box, bg="#000000")
        box_inner.grid(row=0, column=0)
        self.box_inner = box_inner

        self.hex_readout = tk.Label(
            box_inner,
            text="#000000",
            font=("TkFixedFont", 22, "bold"),
            bg="#000000",
            fg="#FFFFFF",
        )
        self.hex_readout.pack()

        self.detail_readout = tk.Label(
            box_inner,
            text="rgb(0, 0, 0)",
            font=("TkFixedFont", 11),
            bg="#000000",
            fg="#FFFFFF",
        )
        self.detail_readout.pack(pady=(4, 0))

        # Format selector (Bonus: RGB vs HSL)
        fmt_frame = ttk.LabelFrame(outer, text="Color Format", padding=(10, 6))
        fmt_frame.grid(row=3, column=0, columnspan=3, sticky="ew", pady=(0, 10))

        rgb_radio = ttk.Radiobutton(
            fmt_frame,
            text="RGB (2-digit Hex: 00-FF)",
            value="RGB",
            variable=self.format_var,
            command=self._on_format_change,
        )
        rgb_radio.grid(row=0, column=0, padx=(0, 16), sticky="w")

        hsl_radio = ttk.Radiobutton(
            fmt_frame,
            text="HSL (H: 0-359, S: 0-100, L: 0-100)",
            value="HSL",
            variable=self.format_var,
            command=self._on_format_change,
        )
        hsl_radio.grid(row=0, column=1, sticky="w")
        self.format_radios = [rgb_radio, hsl_radio]

        # Color component & increment grid
        comp_frame = ttk.LabelFrame(
            outer, text="Color Components & Increments", padding=(10, 8)
        )
        comp_frame.grid(row=4, column=0, columnspan=3, sticky="ew", pady=(0, 10))
        comp_frame.columnconfigure(1, weight=1)
        comp_frame.columnconfigure(2, weight=1)

        ttk.Label(comp_frame, text="Component", font=("TkDefaultFont", 9, "bold")).grid(
            row=0, column=0, sticky="w", padx=(0, 12), pady=(0, 4)
        )
        ttk.Label(
            comp_frame, text="Starting Value", font=("TkDefaultFont", 9, "bold")
        ).grid(row=0, column=1, sticky="w", padx=(0, 12), pady=(0, 4))
        ttk.Label(
            comp_frame, text="Increment / step", font=("TkDefaultFont", 9, "bold")
        ).grid(row=0, column=2, sticky="w", pady=(0, 4))

        default_labels = ["Red (00-FF)", "Green (00-FF)", "Blue (00-FF)"]
        for idx, label_text in enumerate(default_labels):
            lbl = ttk.Label(comp_frame, text=label_text, width=16)
            lbl.grid(row=idx + 1, column=0, sticky="w", padx=(0, 12), pady=4)
            self.comp_labels.append(lbl)

            comp_entry = tk.Entry(
                comp_frame,
                textvariable=self.comp_vars[idx],
                width=12,
                font=("TkFixedFont", 11),
            )
            comp_entry.grid(row=idx + 1, column=1, sticky="ew", padx=(0, 12), pady=4)
            self.comp_entries.append(comp_entry)

            inc_entry = tk.Entry(
                comp_frame,
                textvariable=self.inc_vars[idx],
                width=12,
                font=("TkFixedFont", 11),
            )
            inc_entry.grid(row=idx + 1, column=2, sticky="ew", pady=4)
            self.inc_entries.append(inc_entry)

        # Timing interval (Bonus: configurable interval, default 0.25s)
        timing_frame = ttk.LabelFrame(outer, text="Timing", padding=(10, 8))
        timing_frame.grid(row=5, column=0, columnspan=3, sticky="ew", pady=(0, 10))

        ttk.Label(timing_frame, text="Interval (seconds):").grid(
            row=0, column=0, sticky="w", padx=(0, 8)
        )
        self.interval_entry = tk.Entry(
            timing_frame,
            textvariable=self.interval_var,
            width=10,
            font=("TkFixedFont", 11),
        )
        self.interval_entry.grid(row=0, column=1, sticky="w", padx=(0, 12))
        ttk.Label(
            timing_frame,
            text="Default: 0.25s (250 ms)",
            foreground="#555555",
        ).grid(row=0, column=2, sticky="w")

        # Warning label
        self.warning_label = tk.Label(
            outer,
            textvariable=self.warning_var,
            fg="#B00020",
            wraplength=410,
            justify="left",
            font=("TkDefaultFont", 10, "bold"),
        )
        self.warning_label.grid(
            row=6, column=0, columnspan=3, sticky="w", pady=(0, 10)
        )

        # Action buttons
        btn_frame = ttk.Frame(outer)
        btn_frame.grid(row=7, column=0, columnspan=3, sticky="ew")
        btn_frame.columnconfigure(0, weight=1)
        btn_frame.columnconfigure(1, weight=1)

        self.toggle_button = ttk.Button(
            btn_frame,
            text="Start",
            command=self.toggle_cycle,
        )
        self.toggle_button.grid(row=0, column=0, sticky="ew", padx=(0, 6))

        self.reset_button = ttk.Button(
            btn_frame,
            text="Reset",
            command=self.reset_color,
        )
        self.reset_button.grid(row=0, column=1, sticky="ew", padx=(6, 0))

    def _bind_traces(self) -> None:
        for var in self.comp_vars:
            var.trace_add("write", self._on_component_edited)
        for var in self.inc_vars:
            var.trace_add("write", self._on_other_input_edited)
        self.interval_var.trace_add("write", self._on_other_input_edited)

    def _on_component_edited(self, *_args: object) -> None:
        if self._suppress_trace or self.is_running:
            return
        self._apply_starting_color_from_inputs()

    def _on_other_input_edited(self, *_args: object) -> None:
        if self._suppress_trace or self.is_running:
            return
        self.validate_all_inputs()

    def _component_names(self) -> list[str]:
        if self.format_var.get() == "RGB":
            return ["Red", "Green", "Blue"]
        return ["Hue", "Saturation", "Lightness"]

    def validate_all_inputs(
        self,
    ) -> tuple[bool, str, tuple[int, int, int] | None, tuple[int, int, int] | None, int | None]:
        """Validate all component, increment, and interval inputs.

        Returns (is_valid, warning_message, components, increments, interval_ms).
        """
        fmt = self.format_var.get()
        names = self._component_names()
        parsed_comps: list[int] = []

        # Validate components
        if fmt == "RGB":
            for idx, (var, name) in enumerate(zip(self.comp_vars, names)):
                ok, msg = validate_hex_component(var.get(), name)
                self._set_entry_valid_style(self.comp_entries[idx], ok)
                if not ok:
                    self.warning_var.set(msg)
                    return False, msg, None, None, None
                parsed_comps.append(parse_hex_component(var.get()))
        else:
            ranges = [(0, 359), (0, 100), (0, 100)]
            for idx, (var, name, (lo, hi)) in enumerate(
                zip(self.comp_vars, names, ranges)
            ):
                ok, msg = validate_int_range(var.get(), lo, hi, name)
                self._set_entry_valid_style(self.comp_entries[idx], ok)
                if not ok:
                    self.warning_var.set(msg)
                    return False, msg, None, None, None
                parsed_comps.append(int(var.get().strip()))

        # Validate increments
        parsed_incs: list[int] = []
        for idx, (var, name) in enumerate(zip(self.inc_vars, names)):
            ok, msg = validate_increment(var.get(), name)
            self._set_entry_valid_style(self.inc_entries[idx], ok)
            if not ok:
                self.warning_var.set(msg)
                return False, msg, None, None, None
            parsed_incs.append(int(var.get().strip()))

        # Validate interval
        ok, msg = validate_interval(self.interval_var.get())
        self._set_entry_valid_style(self.interval_entry, ok)
        if not ok:
            self.warning_var.set(msg)
            return False, msg, None, None, None
        interval_ms = max(20, int(round(float(self.interval_var.get().strip()) * 1000)))

        self.warning_var.set("")
        return (
            True,
            "",
            (parsed_comps[0], parsed_comps[1], parsed_comps[2]),
            (parsed_incs[0], parsed_incs[1], parsed_incs[2]),
            interval_ms,
        )

    @staticmethod
    def _set_entry_valid_style(entry: tk.Entry, is_valid: bool) -> None:
        entry.configure(
            highlightthickness=1,
            highlightbackground="#CCCCCC" if is_valid else "#B00020",
            highlightcolor="#4A90D9" if is_valid else "#B00020",
        )

    def _apply_starting_color_from_inputs(self) -> None:
        ok, _msg, comps, _incs, _interval_ms = self.validate_all_inputs()
        if ok and comps is not None:
            self.current_values = comps
            self._render_color_box()

    def _render_color_box(self) -> None:
        fmt = self.format_var.get()
        c0, c1, c2 = self.current_values
        if fmt == "RGB":
            r, g, b = c0, c1, c2
            hex_code = rgb_to_hex(r, g, b)
            detail_text = f"rgb({r}, {g}, {b})"
        else:
            r, g, b = hsl_to_rgb(c0, c1, c2)
            hex_code = rgb_to_hex(r, g, b)
            detail_text = f"hsl({c0}, {c1}%, {c2}%)  |  rgb({r}, {g}, {b})"

        fg = contrasting_text_color(r, g, b)
        self.color_box.configure(bg=hex_code)
        self.box_inner.configure(bg=hex_code)
        self.hex_readout.configure(text=hex_code, bg=hex_code, fg=fg)
        self.detail_readout.configure(text=detail_text, bg=hex_code, fg=fg)

    def _on_format_change(self) -> None:
        if self.is_running:
            return
        fmt = self.format_var.get()
        self._suppress_trace = True
        try:
            if fmt == "HSL":
                # Convert current RGB color to HSL for continuity when possible
                r, g, b = self.current_values
                h, s, l = rgb_to_hsl(r, g, b)
                labels = ["Hue (0-359)", "Saturation (0-100%)", "Lightness (0-100%)"]
                values = [str(h), str(s), str(l)]
                self.current_values = (h, s, l)
            else:
                h, s, l = self.current_values
                r, g, b = hsl_to_rgb(h, s, l)
                labels = ["Red (00-FF)", "Green (00-FF)", "Blue (00-FF)"]
                values = [f"{r:02X}", f"{g:02X}", f"{b:02X}"]
                self.current_values = (r, g, b)

            for idx, label_text in enumerate(labels):
                self.comp_labels[idx].configure(text=label_text)
                self.comp_vars[idx].set(values[idx])
        finally:
            self._suppress_trace = False

        self.validate_all_inputs()
        self._render_color_box()

    def _set_inputs_enabled(self, enabled: bool) -> None:
        entry_state = "normal" if enabled else "disabled"
        widget_state = "normal" if enabled else "disabled"
        for entry in self.comp_entries + self.inc_entries:
            entry.configure(state=entry_state)
        self.interval_entry.configure(state=entry_state)
        for radio in self.format_radios:
            radio.configure(state=widget_state)
        self.reset_button.configure(state=widget_state)

    def toggle_cycle(self) -> None:
        """Start or stop the color cycling timer."""
        if self.is_running:
            self.stop_cycle()
        else:
            self.start_cycle()

    def start_cycle(self) -> None:
        """Validate inputs, lock controls, and begin periodic color updates."""
        ok, msg, comps, incs, interval_ms = self.validate_all_inputs()
        if not ok or comps is None or incs is None or interval_ms is None:
            if self.show_dialogs:
                messagebox.showwarning("Invalid Color Input", msg)
            return

        # Normalize 1-digit hex inputs to 2 digits on start in RGB mode
        if self.format_var.get() == "RGB":
            self._suppress_trace = True
            try:
                for var, val in zip(self.comp_vars, comps):
                    var.set(f"{val:02X}")
            finally:
                self._suppress_trace = False

        self.increments = incs
        self.interval_ms = interval_ms
        self.is_running = True
        self.toggle_button.configure(text="Stop")
        self._set_inputs_enabled(False)
        self._schedule_next_tick()

    def stop_cycle(self) -> None:
        """Stop periodic color updates and re-enable controls."""
        self.is_running = False
        if self._after_id is not None:
            self.root.after_cancel(self._after_id)
            self._after_id = None
        self.toggle_button.configure(text="Start")
        self._set_inputs_enabled(True)

    def reset_color(self) -> None:
        """Reset the displayed box color back to the starting component inputs."""
        if self.is_running:
            return
        self._apply_starting_color_from_inputs()

    def _schedule_next_tick(self) -> None:
        if not self.is_running:
            return
        self._after_id = self.root.after(self.interval_ms, self._on_tick)

    def _on_tick(self) -> None:
        if not self.is_running:
            return
        self.step_once()
        self._schedule_next_tick()

    def step_once(self) -> None:
        """Advance current color by one increment step and refresh display."""
        c0, c1, c2 = self.current_values
        d0, d1, d2 = self.increments
        if self.format_var.get() == "RGB":
            self.current_values = step_rgb(c0, c1, c2, d0, d1, d2)
        else:
            self.current_values = step_hsl(c0, c1, c2, d0, d1, d2)
        self._render_color_box()


def main() -> None:
    """Launch the ColorCycle application."""
    root = tk.Tk()
    ColorCycleApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
