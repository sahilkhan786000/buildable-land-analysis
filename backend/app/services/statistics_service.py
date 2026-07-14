from typing import Dict, List

from shapely.geometry.base import BaseGeometry

from app.models.response import LayerBreakdown
from app.services.constraint_service import ConstraintResult
from app.services.geometry_utils import (
    calculate_area,
    calculate_percentage,
)
from app.services.overlay_service import OverlayService


class StatisticsService:
    """
    Responsible for generating numerical statistics.

    Responsibilities
    ----------------
    - Parcel summary
    - Per-layer breakdown
    - Applied setback buffers

    No geometry manipulation happens here.
    """

    # ------------------------------------------------------------------

    @staticmethod
    def build_breakdown(
        constraint_results: Dict[str, ConstraintResult],
        parcel_area: float,
    ) -> List[LayerBreakdown]:
        """
        Generate per-layer statistics.
        """

        breakdown = []

        for result in constraint_results.values():

            removed_area = (
                OverlayService.calculate_layer_area(
                    result.layer
                )
            )

            breakdown.append(
                LayerBreakdown(
                    layer=result.name,
                    removed_area=round(
                        removed_area,
                        2,
                    ),
                    percentage=round(
                        calculate_percentage(
                            removed_area,
                            parcel_area,
                        ),
                        2,
                    ),
                    feature_count=result.feature_count,
                    buffer_distance=result.buffer_distance,
                )
            )

        return sorted(
            breakdown,
            key=lambda item: item.removed_area,
            reverse=True,
        )

    # ------------------------------------------------------------------

    @staticmethod
    def build_summary(
        parcel_geometry: BaseGeometry,
        restricted_geometry: BaseGeometry | None,
        buildable_geometry: BaseGeometry,
    ) -> Dict[str, float]:
        """
        Generate parcel summary statistics.

        This method is the single source of truth for
        parcel area calculations.
        """

        parcel_area = calculate_area(
            parcel_geometry
        )

        restricted_area = calculate_area(
            restricted_geometry
        )

        buildable_area = calculate_area(
            buildable_geometry
        )

        return {

            "parcel_area": round(
                parcel_area,
                2,
            ),

            "restricted_area": round(
                restricted_area,
                2,
            ),

            "buildable_area": round(
                buildable_area,
                2,
            ),

            "restricted_percentage": round(
                calculate_percentage(
                    restricted_area,
                    parcel_area,
                ),
                2,
            ),

            "buildable_percentage": round(
                calculate_percentage(
                    buildable_area,
                    parcel_area,
                ),
                2,
            ),
        }

    # ------------------------------------------------------------------

    @staticmethod
    def recalculate_summary(
        parcel_geometry: BaseGeometry,
        restricted_geometry: BaseGeometry | None,
        buildable_geometry: BaseGeometry,
    ) -> Dict[str, float]:
        """
        Recalculate summary statistics after
        user edits.

        This delegates to build_summary() so
        both the analysis workflow and edit
        workflow always use the exact same
        calculations.
        """

        return StatisticsService.build_summary(
            parcel_geometry,
            restricted_geometry,
            buildable_geometry,
        )

    # ------------------------------------------------------------------

    @staticmethod
    def build_applied_buffers(
        constraint_results: Dict[str, ConstraintResult],
    ) -> Dict[str, float]:
        """
        Return the setback distance applied to
        every processed constraint layer.
        """

        return {

            result.name: result.buffer_distance

            for result in constraint_results.values()

        }