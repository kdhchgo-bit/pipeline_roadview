"""Geometry normalization and map path extraction."""

from collections.abc import Sequence

from pyproj import CRS, Geod, Transformer
from shapely.errors import GEOSException
from shapely.geometry import (
    GeometryCollection,
    LineString,
    MultiLineString,
    MultiPolygon,
    Point,
    Polygon,
)
from shapely.geometry.base import BaseGeometry
from shapely.ops import transform as shapely_transform

from roadview_core.constants import MAX_MAP_POINTS_PER_PATH
from roadview_core.models import LatLon


def normalize_geometry(geom: BaseGeometry | None) -> BaseGeometry | None:
    """Return the representative geometry used for analysis."""
    if geom is None or geom.is_empty:
        return None
    if isinstance(geom, LineString | Polygon):
        return geom
    if geom.geom_type == "LinearRing":
        return LineString(geom.coords)
    if isinstance(geom, MultiLineString):
        return max(geom.geoms, key=lambda item: item.length) if geom.geoms else None
    if isinstance(geom, MultiPolygon):
        return max(geom.geoms, key=lambda item: item.area) if geom.geoms else None
    if isinstance(geom, GeometryCollection):
        for subgeom in geom.geoms:
            normalized = normalize_geometry(subgeom)
            if normalized is not None:
                return normalized
    return None


def midpoint_point(geom: BaseGeometry) -> Point:
    """Return a point suitable for reverse geocoding and roadview lookup."""
    if isinstance(geom, LineString):
        if geom.length == 0:
            return geom.interpolate(0)
        return geom.interpolate(geom.length / 2.0)
    if isinstance(geom, Polygon):
        return geom.representative_point()
    return geom.centroid


def geodesic_length_m(latlon_geom: BaseGeometry, geod: Geod) -> float:
    """Measure a WGS84 geometry in meters."""
    def line_length(line: LineString) -> float:
        coords = list(line.coords)
        if len(coords) < 2:
            return 0.0
        lons, lats = zip(*coords)
        return abs(geod.line_length(lons, lats))

    if isinstance(latlon_geom, LineString):
        return line_length(latlon_geom)
    if isinstance(latlon_geom, Polygon):
        return line_length(LineString(latlon_geom.exterior.coords))
    if isinstance(latlon_geom, MultiLineString):
        return sum(line_length(line) for line in latlon_geom.geoms)
    if isinstance(latlon_geom, MultiPolygon):
        return sum(line_length(LineString(poly.exterior.coords)) for poly in latlon_geom.geoms)
    return 0.0


def simplify_geometry_for_map(geom: BaseGeometry, crs: CRS) -> BaseGeometry:
    """Simplify geometry before sending it into an embedded map."""
    tolerance = 0.5 if crs.is_projected else 0.000005
    try:
        simplified = geom.simplify(tolerance, preserve_topology=True)
    except GEOSException:
        return geom
    if simplified is not None and not simplified.is_empty:
        return simplified
    return geom


def thin_path(path: list[LatLon], max_points: int = MAX_MAP_POINTS_PER_PATH) -> list[LatLon]:
    """Thin a path while preserving the final coordinate."""
    if len(path) <= max_points:
        return path
    step = max(1, len(path) // max_points)
    thinned = path[::step]
    if path[-1] != thinned[-1]:
        thinned.append(path[-1])
    return thinned


def coords_to_latlon_path(coords: Sequence[Sequence[float]]) -> list[LatLon]:
    """Convert lon/lat coordinate pairs into viewer lat/lon pairs."""
    path: list[LatLon] = []
    for coord in coords:
        if len(coord) < 2:
            continue
        lon = float(coord[0])
        lat = float(coord[1])
        path.append((lat, lon))
    return thin_path(path)


def geometry_paths_from_latlon(latlon_geom: BaseGeometry) -> list[list[LatLon]]:
    """Extract map-renderable lat/lon paths from a WGS84 geometry."""
    if isinstance(latlon_geom, LineString):
        return [coords_to_latlon_path(list(latlon_geom.coords))]
    if isinstance(latlon_geom, Polygon):
        return [coords_to_latlon_path(list(latlon_geom.exterior.coords))]
    if isinstance(latlon_geom, MultiLineString):
        return [
            coords_to_latlon_path(list(line.coords))
            for line in latlon_geom.geoms
            if len(line.coords) >= 2
        ]
    if isinstance(latlon_geom, MultiPolygon):
        return [
            coords_to_latlon_path(list(poly.exterior.coords))
            for poly in latlon_geom.geoms
            if len(poly.exterior.coords) >= 3
        ]
    return []


def transform_geometry(geom: BaseGeometry, transformer: Transformer) -> BaseGeometry:
    """Transform a Shapely geometry with a pyproj transformer."""
    return shapely_transform(lambda x, y, z=None: transformer.transform(x, y), geom)
