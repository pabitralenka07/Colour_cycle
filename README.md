# ColorCycle (Python / Tkinter)

Interactive desktop application to explore how incremental changes to RGB (or HSL) color components transform a fill color over time.

## Features

- **RGB Hex Inputs**: Enter the starting color as three 2-digit hexadecimal components (Red, Green, Blue: `00`–`FF`).
- **Component Increments**: Set signed integer increments applied to each component every tick.
- **Live Color Box**: Watch the filled color box and live CSS readout update every `0.25` seconds by default.
- **Start / Stop Control**: Single toggle button switching between `Start` and `Stop`.
- **Locked While Running**: Component values, increments, format selection, interval, and reset are disabled while cycling.
- **Hex Validation Warning**: Immediate warning banner (and warning dialog on Start) if non-hexadecimal digits are entered in RGB mode.
- **Bonus — Custom Interval**: Configure the step interval in seconds (default `0.25`).
- **Bonus — HSL Format**: Switch between `RGB` and `HSL` (`H: 0–359`, `S: 0–100%`, `L: 0–100%`).

## Run the App

```bash
python3 color_cycle_app.py
```

## Run Tests

```bash
python3 -m unittest discover -s tests -v
```
