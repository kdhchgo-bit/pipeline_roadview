"""Color and path helpers used by the viewer and reports."""

from hashlib import sha1
from pathlib import Path

from roadview_core.constants import DEFAULT_FILE_COLOR, FILE_COLOR_PALETTE


def normalize_hex_color(value: object, fallback: str = DEFAULT_FILE_COLOR) -> str:
    """Return a canonical #rrggbb color, or fallback for invalid input."""
    text = str(value or "").strip()
    if (
        len(text) == 7
        and text.startswith("#")
        and all(ch in "0123456789abcdefABCDEF" for ch in text[1:])
    ):
        return text.lower()
    return fallback


def canonical_path_key(path: str | Path) -> str:
    """Return the stable absolute key used for per-file color settings."""
    return str(Path(path).expanduser().resolve(strict=False))


def default_color_for_path(path: str | Path) -> str:
    """Assign a deterministic palette color to a path."""
    digest = sha1(canonical_path_key(path).encode("utf-8")).digest()
    return FILE_COLOR_PALETTE[digest[0] % len(FILE_COLOR_PALETTE)]


def contrast_text_color(hex_color: str) -> str:
    """Return a readable text color for the supplied background."""
    color = normalize_hex_color(hex_color)
    red = int(color[1:3], 16)
    green = int(color[3:5], 16)
    blue = int(color[5:7], 16)
    luminance = (red * 299 + green * 587 + blue * 114) / 1000
    return "#111111" if luminance >= 145 else "#ffffff"
