import logging
from dataclasses import dataclass
from typing import Dict

import geopandas as gpd
from shapely.geometry.base import BaseGeometry

from app.core.config import GIS_LAYERS
from app.services.buffer_service import BufferService
from app.services.data_loader import loader
from app.services.geometry_utils import clip_layer

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------
# Configured constraint layers
# ---------------------------------------------------------------------

CONSTRAINT_LAYERS = [
    layer_name
    for layer_name in GIS_LAYERS.keys()
    if layer_name != "parcels"
]


# ---------------------------------------------------------------------
# Processed Constraint Layer
# ---------------------------------------------------------------------

@dataclass
class ConstraintResult:
    """
    Represents one processed constraint layer.

    At this stage the layer has already been:
    - Spatially queried
    - Clipped to parcel
    - Buffered

    No geometry merging or statistics are calculated here.
    """

    name: str

    layer: gpd.GeoDataFrame

    feature_count: int

    buffer_distance: float


# ---------------------------------------------------------------------
# Constraint Service
# ---------------------------------------------------------------------

class ConstraintService:
    """
    Responsible only for preparing constraint layers.

    Workflow
    --------
    Spatial Query
        ↓
    Clip
        ↓
    Buffer
        ↓
    Return processed layer
    """

    def __init__(
        self,
        buffer_service: BufferService,
    ):
        self.buffer_service = buffer_service

    # -----------------------------------------------------------------

    def process_layer(
        self,
        layer_name: str,
        parcel_geometry: BaseGeometry,
    ) -> ConstraintResult:
        """
        Process one constraint layer.
        """

        logger.info(f"Processing layer: {layer_name}")

        # -------------------------------------------------------------
        # Spatial Query
        # -------------------------------------------------------------

        queried_layer = loader.query_layer(
            layer_name,
            parcel_geometry,
        )

        if queried_layer.empty:

            logger.info(
                f"{layer_name}: no intersecting features found."
            )

            return ConstraintResult(
                name=layer_name,
                layer=queried_layer,
                feature_count=0,
                buffer_distance=self.buffer_service.get_distance(
                    layer_name
                ),
            )

        logger.info(
            f"{layer_name}: "
            f"{len(queried_layer)} feature(s) after spatial query."
        )

        # -------------------------------------------------------------
        # Clip
        # -------------------------------------------------------------

        clipped_layer = clip_layer(
            queried_layer,
            parcel_geometry,
        )

        logger.info(
            f"{layer_name}: "
            f"{len(clipped_layer)} feature(s) after clipping."
        )

        # -------------------------------------------------------------
        # Buffer
        # -------------------------------------------------------------

        buffered_layer = self.buffer_service.buffer_layer(
            layer_name,
            clipped_layer,
        )

        logger.info(
            f"{layer_name}: "
            f"buffer applied ({self.buffer_service.get_distance(layer_name)} meters)."
        )

        return ConstraintResult(
            name=layer_name,
            layer=buffered_layer,
            feature_count=len(buffered_layer),
            buffer_distance=self.buffer_service.get_distance(
                layer_name
            ),
        )

    # -----------------------------------------------------------------

    def process_constraints(
        self,
        parcel_geometry: BaseGeometry,
    ) -> Dict[str, ConstraintResult]:
        """
        Process every configured constraint layer.
        """

        results: Dict[str, ConstraintResult] = {}

        for layer_name in CONSTRAINT_LAYERS:

            results[layer_name] = self.process_layer(
                layer_name,
                parcel_geometry,
            )

        return results