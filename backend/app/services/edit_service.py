import logging
from typing import Any, Dict

from app.models.request import (
    AnalysisRequest,
    EditRequest,
)

from app.models.response import (
    AnalysisResponse,
)

from app.services.analysis_service import (
    AnalysisService,
)

logger = logging.getLogger(__name__)


class EditService:
    """
    Service responsible for applying
    user edits to an existing analysis.

    Workflow
    --------
    1. Re-run normal analysis.
    2. Apply exclude polygons.
    3. Apply restore polygons.
    4. Recalculate statistics.
    5. Return updated response.
    """

    def __init__(
        self,
        analysis_service: AnalysisService,
    ):

        self.analysis_service = analysis_service

    # ------------------------------------------------------------------

    def _run_analysis(
        self,
        request: EditRequest,
    ) -> Dict[str, Any]:
        """
        Execute the normal buildable land analysis.

        Returns the complete internal analysis
        (geometries + statistics) instead of the
        serialized API response.
        """

        analysis_request = AnalysisRequest(

            parcel_id=request.parcel_id,

            buffers=request.buffers,

        )

        return self.analysis_service.analyze_internal(
            analysis_request,
        )

    # ------------------------------------------------------------------

    def edit(
        self,
        request: EditRequest,
    ) -> AnalysisResponse:
        """
        Apply user edits to an existing analysis.
        """

        logger.info(
            "Applying edits for parcel '%s'.",
            request.parcel_id,
        )

        # ----------------------------------------------------------
        # Run normal analysis
        # ----------------------------------------------------------

        analysis = self._run_analysis(
            request,
        )

        parcel = analysis["parcel"]

        buildable_geometry = analysis[
            "buildable_geometry"
        ]

        # ----------------------------------------------------------
        # Apply user edits
        # ----------------------------------------------------------

        buildable_geometry = (
            self.analysis_service.overlay_service.apply_user_edits(
                parcel_geometry=parcel.geometry,
                buildable_geometry=buildable_geometry,
                exclude_features=request.exclude or [],
                restore_features=request.restore or [],
            )
        )

        # ----------------------------------------------------------
        # Rebuild restricted geometry
        # ----------------------------------------------------------

        restricted_geometry = (
            self.analysis_service.overlay_service.create_restricted_geometry(
                parcel.geometry,
                buildable_geometry,
            )
        )

        # ----------------------------------------------------------
        # Recalculate summary statistics
        # ----------------------------------------------------------

        summary = (
            self.analysis_service.statistics_service.recalculate_summary(
                parcel.geometry,
                restricted_geometry,
                buildable_geometry,
            )
        )

        # ----------------------------------------------------------
        # Recreate GeoDataFrames
        # ----------------------------------------------------------

        (
            parcel_gdf,
            restricted_gdf,
            buildable_gdf,
        ) = self.analysis_service.create_geo_dataframes(
            parcel,
            restricted_geometry,
            buildable_geometry,
        )

        # ----------------------------------------------------------
        # Build updated response
        # ----------------------------------------------------------

        response = self.analysis_service.build_response(
            summary=summary,
            breakdown=analysis["breakdown"],
            applied_buffers=analysis["applied_buffers"],
            parcel_gdf=parcel_gdf,
            restricted_gdf=restricted_gdf,
            buildable_gdf=buildable_gdf,
        )

        logger.info(
            "User edits applied successfully."
        )

        return response