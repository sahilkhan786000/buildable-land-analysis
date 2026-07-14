from typing import Any, Dict, List

from pydantic import BaseModel, Field


class BufferConfig(BaseModel):
    """
    Buffer distances (meters) for each constraint layer.
    """

    wetlands: float = Field(default=30, ge=0)

    floodplain: float = Field(default=0, ge=0)

    buildings: float = Field(default=10, ge=0)


# ---------------------------------------------------------------------


class AnalysisRequest(BaseModel):
    """
    Request body for buildable land analysis.
    """

    parcel_id: str

    buffers: BufferConfig


# ---------------------------------------------------------------------


class EditRequest(BaseModel):
    """
    User edits after analysis.

    exclude:
        Polygons to remove from the buildable area.

    restore:
        Polygons to add back into the buildable area.
    """

    parcel_id: str

    buffers: BufferConfig

    exclude: List[Dict[str, Any]] = Field(
        default_factory=list
    )

    restore: List[Dict[str, Any]] = Field(
        default_factory=list
    )