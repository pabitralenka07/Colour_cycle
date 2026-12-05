<div align="center">

# 🎨 ColorCycle

**An interactive Python desktop app that visualizes incremental RGB & HSL color transitions in real time.**

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)
![GUI](https://img.shields.io/badge/GUI-Tkinter-2B5B84?style=for-the-badge)
![Dependencies](https://img.shields.io/badge/Dependencies-Zero%20External-brightgreen?style=for-the-badge)
![Tests](https://img.shields.io/badge/Tests-11%20Passing-success?style=for-the-badge)
![License](https://img.shields.io/badge/License-TODO-lightgrey?style=for-the-badge)

</div>

---

## 📑 Table of Contents

- [📖 About the Project](#-about-the-project)
- [✨ Features](#-features)
- [🛠️ Tech Stack](#️-tech-stack)
- [📸 Screenshots / Demo](#-screenshots--demo)
- [📂 Project Structure](#-project-structure)
- [⚙️ Getting Started](#️-getting-started)
- [🧪 Testing](#-testing)
- [📡 Usage & Module Reference](#-usage--module-reference)
- [🗺️ Roadmap](#️-roadmap)
- [🤝 Contributing](#-contributing)
- [📄 License](#-license)
- [👤 Author / Contact](#-author--contact)
- [🙏 Acknowledgments](#-acknowledgments)

---

## 📖 About the Project

Color plays a major role in UI/UX design, yet understanding how individual red, green, and blue channels (or hue, saturation, and lightness) interact numerically can feel abstract.

**ColorCycle** solves this by letting you pick a starting color, set per-channel increments, and watch a live color box evolve step by step over time. Every tick updates both the fill color and its CSS notation (`#RRGGBB`, `rgb(...)`, or `hsl(...)`) with automatic contrast-aware text so the readout stays legible from `#000000` to `#FFFFFF`.

---

## ✨ Features

- 🎨 **Hexadecimal RGB Inputs** — Specify a 6-digit CSS starting color across three individual 2-digit hex fields (`Red`, `Green`, `Blue` from `00` to `FF`).
- ➕ **Per-Component Increments** — Assign signed integer increments (`+` or `-`) added to each component on every cycle tick, wrapping seamlessly modulo `256` (RGB) or `360` / `101` (HSL).
- ⏱️ **Configurable Time Interval** — Defaults to `0.25` seconds (`250 ms`) and can be adjusted down to `0.02` seconds.
- 🌈 **RGB & HSL Color Formats** — Switch between `RGB (00-FF)` and `HSL (H: 0-359, S: 0-100%, L: 0-100%)` with automatic color conversion when stopped.
- 🔒 **Input Locking While Running** — Prevents editing components, increments, format, interval, or resetting until cycling is stopped.
- ⏯️ **Single Start / Stop Toggle** — Button label switches dynamically between `Start` when stopped and `Stop` when running.
- ⚠️ **Live Hex Validation & Warnings** — Displays an inline warning banner (and a warning dialog if `Start` is clicked) whenever non-hexadecimal digits or out-of-range values are entered.
- 👁️ **Contrast-Aware Readout** — Automatically switches preview text between `#FFFFFF` and `#000000` based on perceived luminance.

---

## 🛠️ Tech Stack

| Layer | Technology | Purpose |
| :--- | :--- | :--- |
| **Desktop UI** | `tkinter` & `ttk` (Python Standard Library) | Window, form inputs, radio selectors, color preview box, and timer scheduling (`root.after`) |
| **Core Logic** | Python 3.10+ (`colorsys`, `re`) | Hex/range validation, RGB ↔ HSL conversion, luminance calculation, and modular stepping |
| **Testing** | `unittest` (Python Standard Library) | Unit tests for color math/validation and Tkinter GUI state transitions |
| **Version Control** | Git & GitHub | Source control and repository hosting |

> Zero third-party packages are required — everything runs directly on Python's built-in standard library.

---

## 📸 Screenshots / Demo

> **TODO:** Add screenshots or a GIF recording of the running app in a `docs/` folder and update the links below.

| RGB Mode (Idle) | Cycling Active (Inputs Locked) |
| :---: | :---: |
| `TODO: docs/screenshot-rgb.png` | `TODO: docs/screenshot-running.png` |

---

## 📂 Project Structure

```text
Colour_cycle/
├── .gitignore                 # Ignores Python bytecode, caches, virtualenvs, and .DS_Store
├── README.md                  # Project documentation
├── color_cycle_app.py         # Tkinter GUI application (ColorCycleApp) and main() entry point
├── color_logic.py             # Pure validation, RGB/HSL conversion, and color-stepping functions
└── tests/                     # Automated test suite
    └── test_color_logic.py    # Unit tests for color_logic.py and ColorCycleApp GUI behavior
```

---

## ⚙️ Getting Started

### ✅ Prerequisites

- **Python 3.10 or higher** (uses `X | None` union type syntax) with **Tkinter** support enabled.
- Verify your local Python and Tkinter installation:

```bash
python3 --version
python3 -c "import tkinter; print('tkinter ok')"
```

### 📥 Installation

1. **Clone the repository**

```bash
git clone https://github.com/pabitralenka07/Colour_cycle.git
cd Colour_cycle
```

2. *(Optional)* **Create and activate a virtual environment**

```bash
python3 -m venv .venv
source .venv/bin/activate   # On Windows: .venv\Scripts\activate
```

No `pip install` step is needed because the project uses only Python standard library modules.

### ▶️ Running the Project

Launch the desktop application:

```bash
python3 color_cycle_app.py
```

---

## 🧪 Testing

The test suite uses Python's built-in `unittest` module and covers validation, RGB/HSL math, and `ColorCycleApp` state transitions.

```bash
python3 -m unittest discover -s tests -v
```

> **Note:** GUI tests in `TestColorCycleApp` automatically skip gracefully if no graphical display (`Tk`) is available in a headless CI environment.

---

## 📡 Usage & Module Reference

### Using the App

1. **Choose a Color Format**: Keep `RGB (2-digit Hex: 00-FF)` or switch to `HSL (H: 0-359, S: 0-100, L: 0-100)`.
2. **Enter Starting Color & Increments**: Fill in the three starting components (e.g., `00`, `00`, `00`) and integer step increments (e.g., `8`, `4`, `2`).
3. **Set Interval**: Keep the default `0.25` seconds or enter a custom interval (`>= 0.02` seconds).
4. **Click `Start`**: The button switches to `Stop`, inputs lock, and the color box cycles automatically.
5. **Click `Stop` or `Reset`**: Stop cycling at any time to adjust values, or click `Reset` while stopped to snap the preview box back to the starting inputs.

<details>
<summary>📚 <strong>Core Functions in <code>color_logic.py</code></strong> (click to expand)</summary>

| Function | Description |
| :--- | :--- |
| `validate_hex_component(value, name)` | Validates a 1–2 digit hex string (`0-9`, `A-F`) and returns `(is_valid, warning_message)`. |
| `parse_hex_component(value)` | Parses a validated hex component string into an integer (`0`–`255`). |
| `validate_int_range(value, min_val, max_val, name)` | Validates whole-number inputs for HSL components. |
| `validate_increment(value, name)` | Validates signed integer increment inputs. |
| `validate_interval(value, min_seconds=0.02)` | Validates the tick interval in seconds (`>= 0.02`). |
| `rgb_to_hex(r, g, b)` | Formats RGB integers into an uppercase CSS `#RRGGBB` string. |
| `step_rgb(r, g, b, dr, dg, db)` | Adds increments to RGB channels with modulo `256` wrap-around. |
| `hsl_to_rgb(h, s, l)` / `rgb_to_hsl(r, g, b)` | Converts between HSL (`0-359`, `0-100`, `0-100`) and RGB (`0-255`). |
| `step_hsl(h, s, l, dh, ds, dl)` | Advances HSL values with wrap-around (`H % 360`, `S % 101`, `L % 101`). |
| `contrasting_text_color(r, g, b)` | Returns `#000000` or `#FFFFFF` based on perceived luminance. |

</details>

---

## 🗺️ Roadmap

- [x] RGB 2-digit hex component inputs & live hex validation warnings
- [x] Per-component increments with `0.25s` default cycling interval
- [x] `Start` / `Stop` toggle with automatic input locking while running
- [x] Configurable cycle interval & HSL color format support
- [ ] **TODO:** Add application screenshots / demo GIF to `README.md`
- [ ] **TODO:** Add a `LICENSE` file
- [ ] Optional preset color palettes and copy-to-clipboard button for the current CSS color code

---

## 🤝 Contributing

Contributions, bug reports, and feature ideas are welcome!

1. **Fork** the repository
2. **Create a feature branch**: `git checkout -b feat/your-feature-name`
3. **Commit your changes**: `git commit -m "Add your feature description"`
4. **Push to your branch**: `git push origin feat/your-feature-name`
5. **Open a Pull Request**

---

## 📄 License

> **TODO:** No `LICENSE` file is currently present in this repository. Add a `LICENSE` file (for example, MIT License) and update this section and the license badge at the top of `README.md`.

---

## 👤 Author / Contact

- **Author:** Pabitra Lenka (`PabitraLenka`)
- **Email:** pabitralenka489@gmail.com
- **GitHub:** [@pabitralenka07](https://github.com/pabitralenka07) — **TODO:** Verify GitHub profile link / add social links if desired.

---

## 🙏 Acknowledgments

- Inspired by the classic **ColorCycle** beginner app idea for learning CSS hex and RGB/HSL color spaces.
- Built with Python's standard library (`tkinter`, `colorsys`, `unittest`).
