from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
)

from app.api.dependencies import (
    get_analysis_service,
)

from app.models.request import (
    AnalysisRequest,
)

from app.models.response import (
    AnalysisResponse,
)

from app.services.analysis_service import (
    AnalysisService,
)

router = APIRouter(
    prefix="/analysis",
    tags=["Analysis"],
)


@router.post(
    "/",
    response_model=AnalysisResponse,
)
def analyze_parcel(
    request: AnalysisRequest,
    service: AnalysisService = Depends(
        get_analysis_service,
    ),
):
    """
    Perform buildable land analysis.
    """

    try:

        return service.analyze(
            request
        )

    except ValueError as exc:

        raise HTTPException(

            status_code=404,

            detail=str(exc),

        )

    except RuntimeError as exc:

        raise HTTPException(

            status_code=500,

            detail=str(exc),

        )

    except Exception:

        raise HTTPException(

            status_code=500,

            detail="Unexpected server error.",

        )