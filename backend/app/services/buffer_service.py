from typing import Union

import geopandas as gpd

from app.models.request import BufferConfig
from app.services.geometry_utils import apply_buffer


class BufferService:
    """
    Applies configurable setback buffers
    to constraint layers.
    """

    def __init__(self, buffers: Union[BufferConfig, dict]):

        if isinstance(buffers, BufferConfig):
            self.buffers = buffers.model_dump()
        else:
            self.buffers = buffers

    # ------------------------------------------------------------------

    def get_distance(self, layer_name: str) -> float:
        """
        Return configured setback distance.
        """

        return float(
            self.buffers.get(layer_name, 0)
        )

    # ------------------------------------------------------------------

    def buffer_layer(
        self,
        layer_name: str,
        layer: gpd.GeoDataFrame,
    ) -> gpd.GeoDataFrame:
        """
        Apply buffer to every feature
        of a constraint layer.
        """

        if layer.empty:
            return layer.copy()

        distance = self.get_distance(layer_name)

        if distance <= 0:
            return layer.copy()

        buffered = layer.copy()

        buffered["geometry"] = buffered.geometry.apply(
            lambda geom: apply_buffer(
                geom,
                distance,
            )
        )

        return buffered