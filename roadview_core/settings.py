"""Settings parsing for roadview analysis tools."""

from dataclasses import dataclass, field
import json
from pathlib import Path
from typing import Mapping

from roadview_core.constants import DEFAULT_SOURCE_EPSG, MAP_MODE_IDS, MAX_OBJECTS
from roadview_core.json_types import JsonObject, JsonValue


def setting_bool(value: object, default: bool = True) -> bool:
    """Parse persisted GUI booleans that may be stored as strings."""
    if isinstance(value, bool):
        return value
    if isinstance(value, str):
        lowered = value.strip().lower()
        if lowered in {"1", "true", "yes", "y", "on"}:
            return True
        if lowered in {"0", "false", "no", "n", "off"}:
            return False
    return default


def normalize_map_mode(value: object) -> str:
    """Normalize user-facing map mode labels to internal ids."""
    mode = str(value or "").strip().lower()
    aliases = {
        "": "roadmap",
        "map": "roadmap",
        "road": "roadmap",
        "roadmap": "roadmap",
        "hybrid": "hybrid",
        "satellite": "skyview",
        "skyview": "skyview",
    }
    normalized = aliases.get(mode, "roadmap")
    return normalized if normalized in MAP_MODE_IDS else "roadmap"


@dataclass(frozen=True, slots=True)
class ViewerSettings:
    """Typed view of persisted PipelineRoadviewViewer settings."""

    last_file: str = ""
    last_files: tuple[str, ...] = ()
    rest_key: str = ""
    js_key: str = ""
    epsg: int = DEFAULT_SOURCE_EPSG
    max_objects: int = MAX_OBJECTS
    show_map_markers: bool = True
    address_box_scale: int = 60
    map_mode: str = "roadmap"
    file_colors: Mapping[str, str] = field(default_factory=dict)

    @classmethod
    def from_mapping(cls, raw: Mapping[str, JsonValue]) -> "ViewerSettings":
        """Parse raw JSON settings into typed values."""
        last_files_raw = raw.get("last_files", ())
        last_files = (
            tuple(str(item) for item in last_files_raw if str(item).strip())
            if isinstance(last_files_raw, list | tuple)
            else ()
        )
        colors_raw = raw.get("file_colors", {})
        colors = colors_raw if isinstance(colors_raw, dict) else {}
        return cls(
            last_file=str(raw.get("last_file", "")),
            last_files=last_files,
            rest_key=str(raw.get("rest_key", "")),
            js_key=str(raw.get("js_key", "")),
            epsg=_int_from_raw(raw.get("epsg"), DEFAULT_SOURCE_EPSG),
            max_objects=max(1, _int_from_raw(raw.get("max_objects"), MAX_OBJECTS)),
            show_map_markers=setting_bool(raw.get("show_map_markers"), True),
            address_box_scale=max(30, min(200, _int_from_raw(raw.get("address_box_scale"), 60))),
            map_mode=normalize_map_mode(raw.get("map_mode", "roadmap")),
            file_colors={str(key): str(value) for key, value in colors.items()},
        )

    def without_secrets(self) -> dict[str, object]:
        """Return settings safe for examples or reports."""
        return {
            "last_file": self.last_file,
            "last_files": list(self.last_files),
            "rest_key": "",
            "js_key": "",
            "epsg": str(self.epsg),
            "max_objects": str(self.max_objects),
            "show_map_markers": self.show_map_markers,
            "address_box_scale": str(self.address_box_scale),
            "map_mode": self.map_mode,
            "file_colors": dict(self.file_colors),
        }


def _int_from_raw(value: object, default: int) -> int:
    try:
        return int(str(value).strip())
    except (TypeError, ValueError):
        return default


def load_viewer_settings(path: Path) -> ViewerSettings:
    """Load settings JSON from disk."""
    if not path.exists():
        return ViewerSettings()
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return ViewerSettings()
    return ViewerSettings.from_mapping(data) if isinstance(data, dict) else ViewerSettings()
