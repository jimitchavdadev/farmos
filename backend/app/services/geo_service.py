import math
from typing import Any

from shapely.geometry import shape


def compute_polygon_metrics(boundary_geojson: dict[str, Any]) -> tuple[float, float, float]:
    """Compute area in hectares and centroid (lat, lng) from a GeoJSON Polygon."""
    try:
        geom = shape(boundary_geojson)
    except Exception as exc:
        raise ValueError("Invalid polygon geometry") from exc
    if not geom.is_valid or geom.is_empty:
        raise ValueError("Invalid polygon geometry")

    centroid = geom.centroid
    centroid_lat = round(float(centroid.y), 6)
    centroid_lng = round(float(centroid.x), 6)

    # Approximate meters-per-degree at centroid latitude for WGS84 coordinates.
    lat_rad = math.radians(centroid_lat)
    meters_per_deg_lat = 111_132.92 - 559.82 * math.cos(2 * lat_rad)
    meters_per_deg_lng = 111_412.84 * math.cos(lat_rad)

    area_sq_meters = abs(geom.area) * meters_per_deg_lat * meters_per_deg_lng
    area_ha = round(max(area_sq_meters / 10_000.0, 0.01), 2)
    return area_ha, centroid_lat, centroid_lng
