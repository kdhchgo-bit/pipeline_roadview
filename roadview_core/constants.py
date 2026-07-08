"""Constants shared by the roadview analysis core."""

from typing import Final

KAKAO_LOCAL_BASE: Final = "https://dapi.kakao.com"
MAX_OBJECTS: Final = 2_000
DEFAULT_SOURCE_EPSG: Final = 5186
DEFAULT_FILE_COLOR: Final = "#2a7de1"
MINI_LIST_LIMIT: Final = 800
MAX_MAP_POINTS_PER_PATH: Final = 500
FILE_COLOR_PALETTE: Final = (
    "#2a7de1",
    "#e53935",
    "#43a047",
    "#fb8c00",
    "#8e24aa",
    "#00897b",
    "#d81b60",
    "#546e7a",
)
MAP_MODE_IDS: Final = {
    "roadmap": "ROADMAP",
    "hybrid": "HYBRID",
    "skyview": "SKYVIEW",
}
