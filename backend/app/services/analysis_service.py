import logging
import time
from typing import Dict, Tuple

from geopandas import GeoDataFrame
from pandas import Series
from shapely.geometry.base import BaseGeometry

from app.core.config import API_CRS
from app.models.request import AnalysisRequest
from app.models.response import AnalysisResponse
from app.services.buffer_service import BufferService
from app.services.constraint_service import (
    ConstraintResult,
    ConstraintService,
)
from app.services.data_loader import loader
from app.services.overlay_service import OverlayService
from app.services.statistics_service import StatisticsService
from app.utils.geojson import gdf_to_geojson

logger = logging.getLogger(__name__)


class AnalysisService:
    """
    Main orchestration service for Buildable Land Analysis.

    Workflow
    --------
    1. Load parcel
    2. Process constraint layers
    3. Merge restricted geometry
    4. Compute buildable geometry
    5. Generate statistics
    6. Convert geometries to GeoJSON
    7. Return API response

    No GIS logic is implemented here.
    """

    def __init__(self, data_loader=loader):
        self.loader = data_loader
        self.overlay_service = OverlayService()
        self.statistics_service = StatisticsService()

    # ------------------------------------------------------------------

    def _get_parcel(
        self,
        parcel_id: str,
    ) -> Series:
        """
        Retrieve parcel from loaded dataset.
        """
        parcel = self.loader.get_parcel(parcel_id)

        if parcel is None:
            raise ValueError(
                f"Parcel '{parcel_id}' not found."
            )

        return parcel

    # ------------------------------------------------------------------

    def _process_constraints(
        self,
        request: AnalysisRequest,
        parcel_geometry: BaseGeometry,
    ) -> Dict[str, ConstraintResult]:
        """
        Process every configured constraint layer.
        """
        buffer_service = BufferService(
            request.buffers
        )

        constraint_service = ConstraintService(
            buffer_service
        )

        return constraint_service.process_constraints(
            parcel_geometry
        )

    # ------------------------------------------------------------------

    def _create_geometries(
        self,
        parcel: Series,
        constraint_results: Dict[str, ConstraintResult],
    ) -> Tuple[
        BaseGeometry | None,
        BaseGeometry,
    ]:
        """
        Create restricted and buildable geometries.
        """
        restricted_geometry = (
            self.overlay_service.merge_constraint_layers(
                constraint_results
            )
        )

        buildable_geometry = (
            self.overlay_service.create_buildable_geometry(
                parcel.geometry,
                restricted_geometry,
            )
        )

        return (
            restricted_geometry,
            buildable_geometry,
        )

    # ------------------------------------------------------------------

    def _create_geo_dataframes(
        self,
        parcel: Series,
        restricted_geometry: BaseGeometry | None,
        buildable_geometry: BaseGeometry,
    ) -> Tuple[
        GeoDataFrame,
        GeoDataFrame,
        GeoDataFrame,
    ]:
        """
        Convert geometries into GeoDataFrames.
        """
        crs = self.loader.get_layer(
            "parcels"
        ).crs

        parcel_gdf = (
            self.overlay_service.create_parcel_gdf(
                parcel.geometry,
                crs,
            )
        )

        restricted_gdf = (
            self.overlay_service.create_restricted_gdf(
                restricted_geometry,
                crs,
            )
        )

        buildable_gdf = (
            self.overlay_service.create_buildable_gdf(
                buildable_geometry,
                crs,
            )
        )

        return (
            parcel_gdf,
            restricted_gdf,
            buildable_gdf,
        )

    # ------------------------------------------------------------------

    def _build_response(
        self,
        summary: Dict[str, float],
        breakdown,
        applied_buffers,
        parcel_gdf: GeoDataFrame,
        restricted_gdf: GeoDataFrame,
        buildable_gdf: GeoDataFrame,
    ) -> AnalysisResponse:
        """
        Convert GeoDataFrames into GeoJSON and
        assemble the final API response.

        NOTE
        ----
        Spatial analysis is performed using the
        projected CRS (DEFAULT_CRS).

        Before sending to the frontend we convert
        everything into EPSG:4326 because web maps
        (MapLibre / Leaflet / ArcGIS JS) expect
        longitude-latitude coordinates.
        """
        parcel_gdf = parcel_gdf.to_crs(
            API_CRS
        )

        restricted_gdf = restricted_gdf.to_crs(
            API_CRS
        )

        buildable_gdf = buildable_gdf.to_crs(
            API_CRS
        )

        return AnalysisResponse(
            parcel_area=summary["parcel_area"],
            restricted_area=summary[
                "restricted_area"
            ],
            buildable_area=summary[
                "buildable_area"
            ],
            restricted_percentage=summary[
                "restricted_percentage"
            ],
            buildable_percentage=summary[
                "buildable_percentage"
            ],
            applied_buffers=applied_buffers,
            breakdown=breakdown,
            parcel_geojson=gdf_to_geojson(
                parcel_gdf
            ),
            restricted_geojson=gdf_to_geojson(
                restricted_gdf
            ),
            buildable_geojson=gdf_to_geojson(
                buildable_gdf
            ),
        )

    # ------------------------------------------------------------------

    def _analyze_internal(
        self,
        request: AnalysisRequest,
    ) -> Dict:
        """
        Perform the complete analysis workflow and return
        all intermediate objects.

        This method is shared by AnalysisService and
        EditService to avoid duplicating GIS logic.
        """
        # ----------------------------------------------------------
        # Load parcel
        # ----------------------------------------------------------
        parcel = self._get_parcel(
            request.parcel_id,
        )

        logger.info(
            "Parcel loaded successfully."
        )

        # ----------------------------------------------------------
        # Process constraint layers
        # ----------------------------------------------------------
        constraint_results = (
            self._process_constraints(
                request,
                parcel.geometry,
            )
        )

        logger.info(
            "Processed %d constraint layer(s).",
            len(constraint_results),
        )

        # ----------------------------------------------------------
        # Create geometries
        # ----------------------------------------------------------
        (
            restricted_geometry,
            buildable_geometry,
        ) = self._create_geometries(
            parcel,
            constraint_results,
        )

        logger.info(
            "Restricted and buildable geometries created."
        )

        # ----------------------------------------------------------
        # Statistics
        # ----------------------------------------------------------
        summary = (
            self.statistics_service.build_summary(
                parcel.geometry,
                restricted_geometry,
                buildable_geometry,
            )
        )

        breakdown = (
            self.statistics_service.build_breakdown(
                constraint_results,
                summary["parcel_area"],
            )
        )

        applied_buffers = (
            self.statistics_service.build_applied_buffers(
                constraint_results,
            )
        )

        logger.info(
            "Statistics generated successfully."
        )

        # ----------------------------------------------------------
        # GeoDataFrames
        # ----------------------------------------------------------
        (
            parcel_gdf,
            restricted_gdf,
            buildable_gdf,
        ) = self._create_geo_dataframes(
            parcel,
            restricted_geometry,
            buildable_geometry,
        )

        logger.info(
            "GeoDataFrames created."
        )

        return {
            "parcel": parcel,
            "constraint_results": constraint_results,
            "restricted_geometry": restricted_geometry,
            "buildable_geometry": buildable_geometry,
            "summary": summary,
            "breakdown": breakdown,
            "applied_buffers": applied_buffers,
            "parcel_gdf": parcel_gdf,
            "restricted_gdf": restricted_gdf,
            "buildable_gdf": buildable_gdf,
        }

    # ------------------------------------------------------------------

    def build_response(
        self,
        summary: Dict[str, float],
        breakdown,
        applied_buffers,
        parcel_gdf: GeoDataFrame,
        restricted_gdf: GeoDataFrame,
        buildable_gdf: GeoDataFrame,
    ) -> AnalysisResponse:
        """
        Public wrapper around _build_response().

        Used by EditService after user edits have
        modified the geometries.
        """
        return self._build_response(
            summary=summary,
            breakdown=breakdown,
            applied_buffers=applied_buffers,
            parcel_gdf=parcel_gdf,
            restricted_gdf=restricted_gdf,
            buildable_gdf=buildable_gdf,
        )

    # ------------------------------------------------------------------

    def analyze(
        self,
        request: AnalysisRequest,
    ) -> AnalysisResponse:
        """
        Perform complete buildable land analysis.
        """
        logger.info(
            "Starting analysis for parcel '%s'.",
            request.parcel_id,
        )

        start_time = time.perf_counter()

        try:
            # ----------------------------------------------------------
            # Run internal analysis workflow
            # ----------------------------------------------------------
            internal = self._analyze_internal(
                request,
            )

            # ----------------------------------------------------------
            # Build API response
            # ----------------------------------------------------------
            response = self._build_response(
                summary=internal["summary"],
                breakdown=internal["breakdown"],
                applied_buffers=internal["applied_buffers"],
                parcel_gdf=internal["parcel_gdf"],
                restricted_gdf=internal["restricted_gdf"],
                buildable_gdf=internal["buildable_gdf"],
            )

            elapsed = (
                time.perf_counter()
                - start_time
            )

            logger.info(
                "Analysis completed successfully in %.3f seconds.",
                elapsed,
            )

            return response

        # --------------------------------------------------------------
        # Expected application errors
        # --------------------------------------------------------------
        except ValueError:
            logger.exception(
                "Analysis failed due to invalid input."
            )
            raise

        # --------------------------------------------------------------
        # Unexpected errors
        # --------------------------------------------------------------
        except Exception:
            logger.exception(
                "Unexpected error during buildable land analysis."
            )
            raise

    # ------------------------------------------------------------------

    def analyze_internal(
        self,
        request: AnalysisRequest,
    ) -> Dict:
        """
        Public wrapper used by EditService.

        Returns intermediate GIS objects instead of an
        API response.
        """
        return self._analyze_internal(
            request
        )

    # ------------------------------------------------------------------

    def create_geo_dataframes(
        self,
        parcel: Series,
        restricted_geometry: BaseGeometry | None,
        buildable_geometry: BaseGeometry,
    ) -> Tuple[
        GeoDataFrame,
        GeoDataFrame,
        GeoDataFrame,
    ]:
        """
        Public wrapper around _create_geo_dataframes().

        Used by EditService after user edits have
        modified the parcel geometries.
        """
        return self._create_geo_dataframes(
            parcel,
            restricted_geometry,
            buildable_geometry,
        )