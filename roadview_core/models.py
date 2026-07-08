"""Domain models for pipeline roadview analysis."""

from dataclasses import dataclass, field
from typing import Mapping, Sequence

from roadview_core.constants import DEFAULT_FILE_COLOR

LatLon = tuple[float, float]
GeometryPath = Sequence[LatLon]


@dataclass(frozen=True, slots=True)
class AssetFeature:
    """A loaded CAD/SHP object ready for map and roadview rendering."""

    object_id: str
    geometry_type: str
    midpoint: LatLon
    length_m: float
    attributes: Mapping[str, str] = field(default_factory=dict)
    address: str = ""
    label: str = ""
    source_path: str = ""
    source_name: str = ""
    display_color: str = DEFAULT_FILE_COLOR
    geometry_paths: Sequence[GeometryPath] = field(default_factory=list)

    def lat(self) -> float:
        """Return latitude from the midpoint tuple."""
        return self.midpoint[0]

    def lon(self) -> float:
        """Return longitude from the midpoint tuple."""
        return self.midpoint[1]
