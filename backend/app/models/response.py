from typing import Any, Dict, List

from pydantic import BaseModel


class LayerBreakdown(BaseModel):

    layer: str

    removed_area: float

    percentage: float

    feature_count: int

    buffer_distance: float


# ---------------------------------------------------------------------


class AnalysisResponse(BaseModel):

    parcel_area: float

    restricted_area: float

    buildable_area: float

    restricted_percentage: float

    buildable_percentage: float

    applied_buffers: Dict[str, float]

    breakdown: List[LayerBreakdown]

    parcel_geojson: Dict[str, Any]

    restricted_geojson: Dict[str, Any]

    buildable_geojson: Dict[str, Any]