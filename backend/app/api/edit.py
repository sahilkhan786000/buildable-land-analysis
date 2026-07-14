from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
)

from app.api.dependencies import (
    get_edit_service,
)

from app.models.request import (
    EditRequest,
)

from app.models.response import (
    AnalysisResponse,
)

from app.services.edit_service import (
    EditService,
)

router = APIRouter(
    prefix="/edit",
    tags=["Edit"],
)


# ----------------------------------------------------------------------
# Apply User Edits
# ----------------------------------------------------------------------

@router.post(
    "/",
    response_model=AnalysisResponse,
)
def edit_analysis(
    request: EditRequest,
    service: EditService = Depends(
        get_edit_service,
    ),
):
    """
    Apply user edits (exclude/restore polygons)
    to an existing buildable land analysis.
    """

    try:

        return service.edit(
            request,
        )

    except ValueError as exc:

        raise HTTPException(
            status_code=400,
            detail=str(exc),
        )

    except Exception as exc:

        raise HTTPException(
            status_code=500,
            detail=str(exc),
        )