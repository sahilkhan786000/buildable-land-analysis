import json
from typing import Any

import geopandas as gpd
from shapely.geometry import mapping
from shapely.geometry.base import BaseGeometry

from app.core.config import API_CRS


# ----------------------------------------------------------------------
# Geometry
# ----------------------------------------------------------------------

def geometry_to_geojson(
    geometry: BaseGeometry | None,
) -> dict[str, Any]:
    """
    Convert a Shapely geometry into a GeoJSON geometry.
    """

    if geometry is None:

        return {}

    return mapping(geometry)


# ----------------------------------------------------------------------
# GeoDataFrame
# ----------------------------------------------------------------------

def gdf_to_geojson(
    gdf: gpd.GeoDataFrame,
) -> dict[str, Any]:
    """
    Convert a GeoDataFrame into a GeoJSON FeatureCollection.

    Before serialization the GeoDataFrame is reprojected
    into the API CRS (EPSG:4326) so it can be displayed
    correctly in MapLibre.
    """

    if gdf.empty:

        return {
            "type": "FeatureCollection",
            "features": [],
        }

    # Reproject only if necessary
    if gdf.crs != API_CRS:

        gdf = gdf.to_crs(API_CRS)

    return json.loads(
        gdf.to_json()
    )


# ----------------------------------------------------------------------
# Feature
# ----------------------------------------------------------------------

def geometry_feature(
    geometry: BaseGeometry,
    properties: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """
    Convert a geometry into a GeoJSON Feature.
    """

    if properties is None:

        properties = {}

    return {

        "type": "Feature",

        "properties": properties,

        "geometry": mapping(geometry),

    }


# ----------------------------------------------------------------------
# Feature Collection
# ----------------------------------------------------------------------

def feature_collection(
    features: list[dict[str, Any]],
) -> dict[str, Any]:
    """
    Create a GeoJSON FeatureCollection.
    """

    return {

        "type": "FeatureCollection",

        "features": features,

    }