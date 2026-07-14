import logging
from typing import Dict, List

import geopandas as gpd
from pandas import Series
from shapely.geometry.base import BaseGeometry

from app.core.config import (
    DEFAULT_CRS,
    GIS_LAYERS,
    PARCEL_ID_FIELD,
)

logger = logging.getLogger(__name__)


class DataLoader:
    """
    Loads all GIS datasets into memory once at application startup.

    Responsibilities
    ----------------
    - Load GIS layers
    - Validate datasets
    - Reproject to a common CRS
    - Repair invalid geometries
    - Build spatial indexes
    - Provide efficient spatial queries
    """

    def __init__(self):

        self.layers: Dict[str, gpd.GeoDataFrame] = {}

        self._load_all_layers()

    # ------------------------------------------------------------------

    def _load_all_layers(self) -> None:

        logger.info("Loading GIS datasets...")

        for layer_name, path in GIS_LAYERS.items():

            logger.info(f"Loading layer: {layer_name}")

            gdf = self._load_layer(path)

            self.layers[layer_name] = gdf

            logger.info(
                f"{layer_name}: {len(gdf)} features loaded."
            )

        self._validate_parcel_layer()

        logger.info("GIS datasets loaded successfully.")

    # ------------------------------------------------------------------

    def _load_layer(
        self,
        path,
    ) -> gpd.GeoDataFrame:

        gdf = gpd.read_file(path)

        # ----------------------------------------------------------

        if "geometry" not in gdf.columns:
            raise ValueError(
                f"{path.name} has no geometry column."
            )

        # ----------------------------------------------------------

        if gdf.crs is None:
            raise ValueError(
                f"{path.name} has no CRS."
            )

        # ----------------------------------------------------------

        gdf = gdf.to_crs(DEFAULT_CRS)

        # ----------------------------------------------------------

        try:

            gdf["geometry"] = gdf.geometry.make_valid()

        except Exception:

            gdf["geometry"] = gdf.buffer(0)

        # ----------------------------------------------------------

        gdf = gdf[
            gdf.geometry.notnull()
            & (~gdf.geometry.is_empty)
        ]

        # ----------------------------------------------------------

        _ = gdf.sindex

        return gdf

    # ------------------------------------------------------------------

    def _validate_parcel_layer(self) -> None:

        parcels = self.layers["parcels"]

        if PARCEL_ID_FIELD not in parcels.columns:

            raise ValueError(

                f"Parcel ID field '{PARCEL_ID_FIELD}' "

                f"does not exist.\n"

                f"Available columns: {list(parcels.columns)}"

            )

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def get_layer(
        self,
        layer_name: str,
    ) -> gpd.GeoDataFrame:
        """
        Return a copy of one GIS layer.
        """

        if layer_name not in self.layers:

            raise ValueError(
                f"Unknown layer '{layer_name}'."
            )

        return self.layers[layer_name].copy()

    # ------------------------------------------------------------------

    def get_layer_names(self) -> List[str]:
        """
        Return names of all loaded layers.
        """

        return list(self.layers.keys())

    # ------------------------------------------------------------------

    def get_all_parcels(
        self,
    ) -> gpd.GeoDataFrame:
        """
        Return all parcels.
        """

        return self.get_layer(
            "parcels"
        )

    # ------------------------------------------------------------------

    def get_parcel(
        self,
        parcel_id: str,
    ) -> Series | None:
        """
        Return one parcel.
        """

        parcels = self.layers["parcels"]

        result = parcels[
            parcels[PARCEL_ID_FIELD] == parcel_id
        ]

        if result.empty:

            return None

        return result.iloc[0]

    # ------------------------------------------------------------------

    def query_layer(
        self,
        layer_name: str,
        parcel_geometry: BaseGeometry,
    ) -> gpd.GeoDataFrame:
        """
        Return only features intersecting the parcel.

        Uses R-tree spatial indexing.
        """

        layer = self.get_layer(
            layer_name
        )

        candidate_indices = list(

            layer.sindex.intersection(

                parcel_geometry.bounds

            )

        )

        candidates = layer.iloc[
            candidate_indices
        ]

        return candidates[
            candidates.intersects(
                parcel_geometry
            )
        ].copy()


# ----------------------------------------------------------------------

loader = DataLoader()