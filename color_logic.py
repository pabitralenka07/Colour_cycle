"""Pure color validation, conversion, and cycling logic for ColorCycle."""

from __future__ import annotations

import colorsys
import re

HEX_TWO_DIGITS_RE = re.compile(r"^[0-9a-fA-F]{1,2}$")
HEX_CHARS_RE = re.compile(r"^[0-9a-fA-F]*$")


def validate_hex_component(value: str, name: str = "Component") -> tuple[bool, str]:
    """Validate a 2-digit hexadecimal color component string (00-FF)."""
    stripped = value.strip()
    if not HEX_CHARS_RE.match(stripped):
        return (
            False,
            f"Warning: {name} contains non-hexadecimal characters. Use only 0-9 and A-F.",
        )
    if not stripped:
        return (
            False,
            f"Warning: {name} cannot be empty. Enter 2 hexadecimal digits (00-FF).",
        )
    if len(stripped) > 2:
        return (
            False,
            f"Warning: {name} must be at most 2 hexadecimal digits (00-FF).",
        )
    return True, ""


def parse_hex_component(value: str) -> int:
    """Parse a validated 1- or 2-digit hex string into an int in 0..255."""
    return int(value.strip(), 16)


def validate_int_range(
    value: str, min_val: int, max_val: int, name: str
) -> tuple[bool, str]:
    """Validate an integer string within [min_val, max_val]."""
    stripped = value.strip()
    if not stripped:
        return False, f"Warning: {name} cannot be empty ({min_val}-{max_val})."
    try:
        parsed = int(stripped)
    except ValueError:
        return False, f"Warning: {name} must be a whole number ({min_val}-{max_val})."
    if parsed < min_val or parsed > max_val:
        return False, f"Warning: {name} must be between {min_val} and {max_val}."
    return True, ""


def validate_increment(value: str, name: str) -> tuple[bool, str]:
    """Validate a signed integer increment value."""
    stripped = value.strip()
    if not stripped:
        return False, f"Warning: {name} increment cannot be empty."
    try:
        int(stripped)
    except ValueError:
        return False, f"Warning: {name} increment must be an integer."
    return True, ""


def validate_interval(value: str, min_seconds: float = 0.02) -> tuple[bool, str]:
    """Validate the cycle interval in seconds."""
    stripped = value.strip()
    if not stripped:
        return False, "Warning: Interval cannot be empty."
    try:
        seconds = float(stripped)
    except ValueError:
        return False, "Warning: Interval must be a positive number in seconds."
    if seconds < min_seconds:
        return (
            False,
            f"Warning: Interval must be at least {min_seconds:.2f} seconds.",
        )
    return True, ""


def rgb_to_hex(r: int, g: int, b: int) -> str:
    """Format RGB integers (0-255) as a CSS #RRGGBB hex string."""
    return f"#{r % 256:02X}{g % 256:02X}{b % 256:02X}"


def step_rgb(
    r: int, g: int, b: int, dr: int, dg: int, db: int
) -> tuple[int, int, int]:
    """Advance RGB values by increments, wrapping modulo 256 to cycle."""
    return (r + dr) % 256, (g + dg) % 256, (b + db) % 256


def hsl_to_rgb(h: int, s: int, l: int) -> tuple[int, int, int]:
    """Convert HSL (H: 0-359, S: 0-100, L: 0-100) to RGB (0-255)."""
    # Python's colorsys uses HLS order with normalized 0..1 floats.
    r_f, g_f, b_f = colorsys.hls_to_rgb((h % 360) / 360.0, l / 100.0, s / 100.0)
    return round(r_f * 255), round(g_f * 255), round(b_f * 255)


def rgb_to_hsl(r: int, g: int, b: int) -> tuple[int, int, int]:
    """Convert RGB (0-255) to HSL (H: 0-359, S: 0-100, L: 0-100)."""
    h_f, l_f, s_f = colorsys.rgb_to_hls(r / 255.0, g / 255.0, b / 255.0)
    return round(h_f * 360) % 360, round(s_f * 100), round(l_f * 100)


def step_hsl(
    h: int, s: int, l: int, dh: int, ds: int, dl: int
) -> tuple[int, int, int]:
    """Advance HSL values by increments, wrapping within valid ranges to cycle."""
    return (h + dh) % 360, (s + ds) % 101, (l + dl) % 101


def contrasting_text_color(r: int, g: int, b: int) -> str:
    """Return '#000000' or '#FFFFFF' for readable contrast against (r, g, b)."""
    luminance = 0.299 * r + 0.587 * g + 0.114 * b
    return "#000000" if luminance >= 140 else "#FFFFFF"
