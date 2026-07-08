"""SHP and DXF loading for pipeline roadview analysis."""

from pathlib import Path
from collections.abc import Sequence

import ezdxf
import geopandas as gpd
from pyproj import CRS, Geod, Transformer
from shapely.geometry import LineString, Polygon
from shapely.geometry.base import BaseGeometry

from roadview_core.colors import canonical_path_key, default_color_for_path, normalize_hex_color
from roadview_core.constants import DEFAULT_SOURCE_EPSG
from roadview_core.geometry import (
    geodesic_length_m,
    geometry_paths_from_latlon,
    midpoint_point,
    normalize_geometry,
    simplify_geometry_for_map,
    transform_geometry,
)
from roadview_core.models import AssetFeature


def guess_label(attributes: dict[str, str]) -> str:
    """Pick a useful label from common attribute names."""
    for key in ("name", "Name", "NAME", "label", "LABEL", "road", "address", "ID"):
        if key in attributes and attributes[key]:
            return str(attributes[key])
    return ""


def load_features(path: Path, epsg: int | None, limit: int | None = None) -> list[AssetFeature]:
    """Load roadview features from a SHP or DXF file."""
    if not path.exists():
        raise FileNotFoundError(f"Cannot find input file: {path}")
    match path.suffix.lower():
        case ".shp":
            return _load_shapefile(path, epsg, limit)
        case ".dxf":
            return _load_dxf(path, epsg, limit)
        case unsupported:
            raise UnsupportedFeatureFileError(path=path, extension=unsupported)


def load_feature_sources(
    paths: Sequence[Path],
    epsg: int | None,
    limit: int,
    color_map: dict[str, str] | None = None,
) -> tuple[list[AssetFeature], bool]:
    """Load multiple source files and annotate features with source metadata."""
    features: list[AssetFeature] = []
    truncated = False
    colors = color_map or {}
    for source_index, path in enumerate(paths, start=1):
        if len(features) >= limit:
            truncated = True
            break
        remaining = limit - len(features)
        loaded = load_features(path, epsg, limit=remaining + 1)
        if len(loaded) > remaining:
            truncated = True
            loaded = loaded[:remaining]
        color = normalize_hex_color(colors.get(canonical_path_key(path)), default_color_for_path(path))
        for feature in loaded:
            features.append(_with_source(feature, source_index, path, color))
    return features, truncated


def _load_shapefile(path: Path, epsg_hint: int | None, limit: int | None) -> list[AssetFeature]:
    gdf = gpd.read_file(path)
    if gdf.empty:
        return []
    crs = _resolve_shapefile_crs(gdf.crs, epsg_hint)
    if gdf.crs is None:
        gdf = gdf.set_crs(crs, allow_override=True)
    elif epsg_hint and gdf.crs.to_epsg() != epsg_hint:
        gdf = gdf.to_crs(crs)
    transformer = Transformer.from_crs(crs, CRS.from_epsg(4326), always_xy=True)
    geod = Geod(ellps="WGS84")
    features: list[AssetFeature] = []
    for idx, row in gdf.iterrows():
        if limit is not None and len(features) >= limit:
            break
        normalized = normalize_geometry(row.geometry)
        if normalized is None:
            continue
        attributes = {str(key): "" if value is None else str(value) for key, value in row.items() if key != "geometry"}
        features.append(_feature_from_geometry(f"SHP-{idx + 1}", normalized, attributes, crs, transformer, geod))
    return features


def _load_dxf(path: Path, epsg_hint: int | None, limit: int | None) -> list[AssetFeature]:
    doc = ezdxf.readfile(path)
    crs = CRS.from_epsg(epsg_hint or DEFAULT_SOURCE_EPSG)
    transformer = Transformer.from_crs(crs, CRS.from_epsg(4326), always_xy=True)
    geod = Geod(ellps="WGS84")
    features: list[AssetFeature] = []
    idx = 0
    for entity in doc.modelspace():
        if limit is not None and len(features) >= limit:
            break
        geom = _entity_geometry(entity)
        normalized = normalize_geometry(geom)
        if normalized is None:
            continue
        idx += 1
        attributes = {
            "layer": entity.dxf.layer,
            "color": str(entity.dxf.color),
            "linetype": entity.dxf.linetype,
            "handle": entity.dxf.handle,
        }
        features.append(_feature_from_geometry(f"DXF-{idx}", normalized, attributes, crs, transformer, geod))
    return features


def _feature_from_geometry(
    object_id: str,
    normalized: BaseGeometry,
    attributes: dict[str, str],
    crs: CRS,
    transformer: Transformer,
    geod: Geod,
) -> AssetFeature:
    mid_src = midpoint_point(normalized)
    latlon_geom = transform_geometry(normalized, transformer)
    map_geom = simplify_geometry_for_map(normalized, crs)
    map_latlon_geom = transform_geometry(map_geom, transformer)
    mid_latlon = transform_geometry(mid_src, transformer)
    return AssetFeature(
        object_id=object_id,
        geometry_type=normalized.geom_type,
        midpoint=(mid_latlon.y, mid_latlon.x),
        length_m=geodesic_length_m(latlon_geom, geod),
        attributes=attributes,
        label=guess_label(attributes),
        geometry_paths=geometry_paths_from_latlon(map_latlon_geom),
    )


def _entity_geometry(entity) -> BaseGeometry | None:
    dxftype = entity.dxftype()
    if dxftype == "LINE":
        start = entity.dxf.start
        end = entity.dxf.end
        return LineString([(start.x, start.y), (end.x, end.y)])
    if dxftype == "LWPOLYLINE":
        points = [(pt[0], pt[1]) for pt in entity.get_points("xy")]
        return _polyline_geometry(points, bool(entity.closed))
    if dxftype == "POLYLINE":
        points = [(float(point[0]), float(point[1])) for point in entity.points()]
        return _polyline_geometry(points, bool(entity.is_closed))
    if dxftype == "SPLINE":
        points = [(point[0], point[1]) for point in entity.approximate(50)]
        return LineString(points) if len(points) >= 2 else None
    return None


def _polyline_geometry(points: list[tuple[float, float]], closed: bool) -> BaseGeometry | None:
    if len(points) < 2:
        return None
    if closed or points[0] == points[-1]:
        return Polygon(points)
    return LineString(points)


def _resolve_shapefile_crs(crs: CRS | None, epsg_hint: int | None) -> CRS:
    if crs is not None and not epsg_hint:
        return CRS.from_user_input(crs)
    if epsg_hint:
        return CRS.from_epsg(epsg_hint)
    raise MissingCrsError()


def _with_source(feature: AssetFeature, source_index: int, path: Path, color: str) -> AssetFeature:
    return AssetFeature(
        object_id=f"F{source_index}-{feature.object_id}",
        geometry_type=feature.geometry_type,
        midpoint=feature.midpoint,
        length_m=feature.length_m,
        attributes=feature.attributes,
        address=feature.address,
        label=feature.label,
        source_path=canonical_path_key(path),
        source_name=path.name,
        display_color=color,
        geometry_paths=feature.geometry_paths,
    )


class MissingCrsError(RuntimeError):
    """Raised when a SHP file has no CRS and no EPSG hint was supplied."""


class UnsupportedFeatureFileError(ValueError):
    """Raised for unsupported CAD/GIS input formats."""

    def __init__(self, path: Path, extension: str) -> None:
        super().__init__(f"Unsupported file extension {extension!r} for {path}")
        self.path = path
        self.extension = extension
