from functools import lru_cache
from pathlib import Path
import json

# ---------------------------------------------------------------------
# Project Paths
# ---------------------------------------------------------------------

BASE_DIR = Path(__file__).resolve().parents[2]

DATA_DIR = BASE_DIR / "data"

CONFIG_DIR = BASE_DIR / "config"

# ---------------------------------------------------------------------
# Coordinate Reference Systems
# ---------------------------------------------------------------------
#
# DEFAULT_CRS
# Used internally for:
# - Buffering
# - Overlay analysis
# - Area calculations
#
# API_CRS
# Used when returning GeoJSON to the frontend.
# ---------------------------------------------------------------------

DEFAULT_CRS = "EPSG:3857"

API_CRS = "EPSG:4326"

# ---------------------------------------------------------------------
# Parcel Configuration
# ---------------------------------------------------------------------

PARCEL_ID_FIELD = "Prop_ID"

# ---------------------------------------------------------------------
# GIS Layers
# ---------------------------------------------------------------------

GIS_LAYERS = {

    "parcels":
        DATA_DIR / "Parcel" / "parcel.shp",

    "wetlands":
        DATA_DIR / "wetland" / "wetland.geojson",

    "floodplain":
        DATA_DIR / "floodplain" / "floodplain.geojson",

    "buildings":
        DATA_DIR / "building" / "building.geojson",

}

# ---------------------------------------------------------------------
# Validation
# ---------------------------------------------------------------------

def validate_data_files() -> None:
    """
    Ensure every configured GIS dataset exists before
    the application starts.
    """

    missing_files = []

    for layer_name, path in GIS_LAYERS.items():

        if not path.exists():

            missing_files.append(
                f"{layer_name}: {path}"
            )

    if missing_files:

        raise FileNotFoundError(

            "\nMissing GIS datasets:\n\n"

            + "\n".join(missing_files)

        )


# ---------------------------------------------------------------------
# Default Setback Configuration
# ---------------------------------------------------------------------

@lru_cache(maxsize=1)
def load_default_setbacks() -> dict[str, float]:
    """
    Load default setback distances.

    The configuration file is cached so it is only
    read once during application lifetime.

    Example
    -------
    {
        "wetlands": 30,
        "buildings": 10,
        "floodplain": 0
    }
    """

    config_file = CONFIG_DIR / "setbacks.json"

    if not config_file.exists():

        raise FileNotFoundError(
            f"Configuration file not found: {config_file}"
        )

    with open(
        config_file,
        "r",
        encoding="utf-8",
    ) as file:

        data = json.load(file)

    if not isinstance(data, dict):

        raise ValueError(
            "setbacks.json must contain a JSON object."
        )

    return data


# ---------------------------------------------------------------------
# API Metadata
# ---------------------------------------------------------------------

API_TITLE = "Buildable Land Analysis API"

API_VERSION = "1.0.0"

API_DESCRIPTION = (
    "FastAPI backend for buildable land analysis "
    "using public GIS datasets."
)