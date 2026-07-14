from functools import lru_cache

from app.services.analysis_service import AnalysisService
from app.services.data_loader import loader
from app.services.edit_service import EditService


# ----------------------------------------------------------------------
# Analysis Service
# ----------------------------------------------------------------------

@lru_cache(maxsize=1)
def get_analysis_service() -> AnalysisService:
    """
    Shared AnalysisService instance.
    """

    return AnalysisService(
        data_loader=loader,
    )


# ----------------------------------------------------------------------
# Edit Service
# ----------------------------------------------------------------------

@lru_cache(maxsize=1)
def get_edit_service() -> EditService:
    """
    Shared EditService instance.
    """

    return EditService(
        analysis_service=get_analysis_service(),
    )


# ----------------------------------------------------------------------
# Data Loader
# ----------------------------------------------------------------------

@lru_cache(maxsize=1)
def get_data_loader():
    """
    Shared DataLoader instance.
    """

    return loader