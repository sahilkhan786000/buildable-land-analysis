from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
)

from app.api.dependencies import (
    get_data_loader,
)
from app.core.config import (
    load_default_setbacks,
)
from app.utils.geojson import (
    gdf_to_geojson,
)

router = APIRouter(
    prefix="/parcels",
    tags=["Parcels"],
)


# ----------------------------------------------------------------------
# Get Sample Parcels
# ----------------------------------------------------------------------

@router.get("/")
def get_parcels(
    loader=Depends(get_data_loader),
):
    """
    Return a small sample of parcels.

    NOTE
    ----
    Returning the complete parcel dataset can be very large.

    During development only a few parcels are returned.
    Replace `.head(2)` with pagination in production.
    """

    parcels = loader.get_all_parcels().head(2)

    return gdf_to_geojson(
        parcels
    )


# ----------------------------------------------------------------------
# Available Constraint Layers
# ----------------------------------------------------------------------

@router.get("/layers")
def get_available_layers(
    loader=Depends(get_data_loader),
):
    """
    Return all available constraint layers along with
    their default setback distances.
    """

    setbacks = load_default_setbacks()

    layers = []

    for layer_name in loader.get_layer_names():

        if layer_name == "parcels":
            continue

        layers.append(

            {
                "id": layer_name,

                "display_name": layer_name.replace(
                    "_",
                    " ",
                ).title(),

                "default_buffer": setbacks.get(
                    layer_name,
                    0,
                ),
            }

        )

    return {

        "layers": layers

    }


# ----------------------------------------------------------------------
# Get One Parcel
# ----------------------------------------------------------------------

@router.get("/{parcel_id}")
def get_parcel(
    parcel_id: str,
    loader=Depends(get_data_loader),
):
    """
    Return a single parcel.
    """

    parcel = loader.get_parcel(
        parcel_id
    )

    if parcel is None:

        raise HTTPException(

            status_code=404,

            detail=f"Parcel '{parcel_id}' not found.",

        )

    return gdf_to_geojson(

        parcel.to_frame().T

    )