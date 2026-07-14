from typing import Optional

import geopandas as gpd
from shapely.geometry import shape
from shapely.geometry.base import BaseGeometry
from shapely.ops import unary_union

# ---------------------------------------------------------------------
# Geometry Validation
# ---------------------------------------------------------------------


def repair_geometry(
    geometry: BaseGeometry,
) -> BaseGeometry:
    """
    Repair invalid geometry.
    """

    if geometry is None:
        return geometry

    try:

        if not geometry.is_valid:

            geometry = geometry.buffer(0)

    except Exception:

        geometry = geometry.buffer(0)

    return geometry


# ---------------------------------------------------------------------
# Area
# ---------------------------------------------------------------------


def calculate_area(
    geometry: BaseGeometry,
) -> float:
    """
    Calculate area in square meters.
    """

    if geometry is None:
        return 0.0

    return round(
        float(geometry.area),
        2,
    )


# ---------------------------------------------------------------------
# Buffer
# ---------------------------------------------------------------------


def apply_buffer(
    geometry: BaseGeometry,
    distance: float,
) -> BaseGeometry:
    """
    Apply buffer in meters.
    """

    if geometry is None:
        return geometry

    if distance <= 0:
        return geometry

    return repair_geometry(
        geometry.buffer(distance)
    )


# ---------------------------------------------------------------------
# Clip
# ---------------------------------------------------------------------


def clip_layer(
    layer: gpd.GeoDataFrame,
    geometry: BaseGeometry,
) -> gpd.GeoDataFrame:
    """
    Clip a layer to parcel geometry.
    """

    if layer.empty:
        return layer.copy()

    clipped = gpd.clip(
        layer,
        geometry,
    )

    clipped["geometry"] = clipped.geometry.apply(
        repair_geometry
    )

    return clipped


# ---------------------------------------------------------------------
# Union
# ---------------------------------------------------------------------


def merge_geometries(
    layer: gpd.GeoDataFrame,
) -> Optional[BaseGeometry]:
    """
    Merge all geometries into one.
    """

    if layer.empty:
        return None

    return repair_geometry(
        unary_union(
            layer.geometry
        )
    )


# ---------------------------------------------------------------------
# Difference
# ---------------------------------------------------------------------


def subtract_geometry(
    source: BaseGeometry,
    mask: BaseGeometry,
) -> BaseGeometry:
    """
    Remove mask from source.
    """

    if mask is None:
        return source

    return repair_geometry(
        source.difference(mask)
    )


# ---------------------------------------------------------------------
# Intersection
# ---------------------------------------------------------------------


def intersect_geometry(
    geom1: BaseGeometry,
    geom2: BaseGeometry,
) -> BaseGeometry:
    """
    Return intersection of two geometries.
    """

    return repair_geometry(
        geom1.intersection(
            geom2
        )
    )


# ---------------------------------------------------------------------
# Percentage
# ---------------------------------------------------------------------


def calculate_percentage(
    part: float,
    total: float,
) -> float:
    """
    Calculate percentage.
    """

    if total == 0:
        return 0.0

    return round(
        (part / total) * 100,
        2,
    )


# ---------------------------------------------------------------------
# Layer Area
# ---------------------------------------------------------------------


def calculate_layer_area(
    layer: gpd.GeoDataFrame,
) -> float:
    """
    Calculate total layer area.
    """

    if layer.empty:
        return 0.0

    geometry = merge_geometries(
        layer
    )

    return calculate_area(
        geometry
    )


# ---------------------------------------------------------------------
# Layer Geometry
# ---------------------------------------------------------------------


def get_layer_geometry(
    layer: gpd.GeoDataFrame,
) -> Optional[BaseGeometry]:
    """
    Merge all geometries of a layer.
    """

    if layer.empty:
        return None

    return merge_geometries(
        layer
    )


# ---------------------------------------------------------------------
# GeoJSON Conversion
# ---------------------------------------------------------------------


def geojson_to_geometry(
    feature: dict,
) -> Optional[BaseGeometry]:
    """
    Convert a GeoJSON feature into
    a Shapely geometry.
    """

    if not feature:
        return None

    geometry = feature.get(
        "geometry"
    )

    if geometry is None:
        return None

    return repair_geometry(
        shape(
            geometry
        )
    )