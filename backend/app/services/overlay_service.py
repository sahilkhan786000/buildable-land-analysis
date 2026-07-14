import logging
from typing import Dict

import geopandas as gpd
from shapely.geometry.base import BaseGeometry
from shapely.ops import unary_union

from app.services.constraint_service import ConstraintResult
from app.services.geometry_utils import (
    calculate_area,
    geojson_to_geometry,
    repair_geometry,
    subtract_geometry,
)

logger = logging.getLogger(__name__)


class OverlayService:
    """
    Responsible for all spatial overlay operations.

    Responsibilities
    ----------------
    - Merge processed constraint layers
    - Calculate layer geometry
    - Calculate layer area
    - Create buildable geometry
    - Convert geometries into GeoDataFrames
    - Apply user edits
    """

    # ------------------------------------------------------------------

    @staticmethod
    def merge_constraint_layers(
        constraint_results: Dict[str, ConstraintResult],
    ) -> BaseGeometry | None:
        """
        Merge all processed constraint layers into
        a single restricted geometry.
        """

        geometries = []

        for result in constraint_results.values():

            if result.layer.empty:
                continue

            logger.info(
                "Merging layer: %s",
                result.name,
            )

            geometries.extend(
                result.layer.geometry.tolist()
            )

        if not geometries:

            logger.info(
                "No restricted geometry found."
            )

            return None

        logger.info(
            "Merging %d geometries.",
            len(geometries),
        )

        return repair_geometry(
            unary_union(
                geometries,
            )
        )

    # ------------------------------------------------------------------

    @staticmethod
    def calculate_layer_geometry(
        layer: gpd.GeoDataFrame,
    ) -> BaseGeometry | None:
        """
        Merge all geometries of a processed layer.
        """

        if layer.empty:
            return None

        return repair_geometry(
            unary_union(
                layer.geometry.tolist()
            )
        )

    # ------------------------------------------------------------------

    @staticmethod
    def calculate_layer_area(
        layer: gpd.GeoDataFrame,
    ) -> float:
        """
        Calculate area of one processed layer.

        Geometries are merged first to avoid
        double counting overlaps.
        """

        geometry = (
            OverlayService.calculate_layer_geometry(
                layer
            )
        )

        return calculate_area(
            geometry
        )

    # ------------------------------------------------------------------

    @staticmethod
    def create_buildable_geometry(
        parcel_geometry: BaseGeometry,
        restricted_geometry: BaseGeometry | None,
    ) -> BaseGeometry:
        """
        Buildable = Parcel - Restricted
        """

        if restricted_geometry is None:

            logger.info(
                "Entire parcel is buildable."
            )

            return parcel_geometry

        return subtract_geometry(
            parcel_geometry,
            restricted_geometry,
        )

    # ------------------------------------------------------------------

    @staticmethod
    def create_parcel_gdf(
        parcel_geometry: BaseGeometry,
        crs,
    ) -> gpd.GeoDataFrame:

        return gpd.GeoDataFrame(
            geometry=[parcel_geometry],
            crs=crs,
        )

    # ------------------------------------------------------------------

    @staticmethod
    def create_restricted_gdf(
        restricted_geometry: BaseGeometry | None,
        crs,
    ) -> gpd.GeoDataFrame:

        if restricted_geometry is None:

            return gpd.GeoDataFrame(
                geometry=[],
                crs=crs,
            )

        return gpd.GeoDataFrame(
            geometry=[restricted_geometry],
            crs=crs,
        )

    # ------------------------------------------------------------------

    @staticmethod
    def create_buildable_gdf(
        buildable_geometry: BaseGeometry,
        crs,
    ) -> gpd.GeoDataFrame:

        return gpd.GeoDataFrame(
            geometry=[buildable_geometry],
            crs=crs,
        )

    # ------------------------------------------------------------------

    @staticmethod
    def apply_exclude(
        buildable_geometry: BaseGeometry,
        exclude_features: list,
    ) -> BaseGeometry:
        """
        Remove user-drawn exclusion polygons
        from the buildable area.
        """

        if (
            buildable_geometry is None
            or not exclude_features
        ):
            return buildable_geometry

        geometries = [

            geojson_to_geometry(
                feature
            )

            for feature in exclude_features

        ]

        geometries = [

            geometry

            for geometry in geometries

            if geometry is not None

        ]

        if not geometries:
            return buildable_geometry

        exclude_geometry = repair_geometry(
            unary_union(
                geometries
            )
        )

        updated = subtract_geometry(
            buildable_geometry,
            exclude_geometry,
        )

        return repair_geometry(
            updated,
        )

    # ------------------------------------------------------------------

    @staticmethod
    def apply_restore(
        buildable_geometry: BaseGeometry,
        parcel_geometry: BaseGeometry,
        restore_features: list,
    ) -> BaseGeometry:
        """
        Restore user-drawn polygons back into
        the buildable area.
        """

        if (
            buildable_geometry is None
            or not restore_features
        ):
            return buildable_geometry

        geometries = [

            geojson_to_geometry(
                feature
            )

            for feature in restore_features

        ]

        geometries = [

            geometry

            for geometry in geometries

            if geometry is not None

        ]

        if not geometries:
            return buildable_geometry

        restore_geometry = repair_geometry(
            unary_union(
                geometries
            )
        )

        # Never restore outside parcel

        restore_geometry = (
            restore_geometry.intersection(
                parcel_geometry
            )
        )

        updated = buildable_geometry.union(
            restore_geometry,
        )

        return repair_geometry(
            updated,
        )

    # ------------------------------------------------------------------

    @staticmethod
    def apply_user_edits(
        parcel_geometry: BaseGeometry,
        buildable_geometry: BaseGeometry,
        exclude_features: list,
        restore_features: list,
    ) -> BaseGeometry:
        """
        Apply all user edits.

        Order:
        1. Exclude polygons
        2. Restore polygons
        """

        updated = (
            OverlayService.apply_exclude(
                buildable_geometry,
                exclude_features,
            )
        )

        updated = (
            OverlayService.apply_restore(
                updated,
                parcel_geometry,
                restore_features,
            )
        )

        return repair_geometry(
            updated,
        )

    # ------------------------------------------------------------------

    @staticmethod
    def create_restricted_geometry(
        parcel_geometry: BaseGeometry,
        buildable_geometry: BaseGeometry,
    ) -> BaseGeometry | None:
        """
        Restricted = Parcel - Buildable
        """

        restricted = subtract_geometry(
            parcel_geometry,
            buildable_geometry,
        )

        if (
            restricted is None
            or restricted.is_empty
        ):
            return None

        return repair_geometry(
            restricted,
        )