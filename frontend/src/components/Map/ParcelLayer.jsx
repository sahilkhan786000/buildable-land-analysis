import { useEffect } from "react";

import {
  addOrUpdateGeoJSONSource,
} from "../../services/map";

const SOURCE_ID = "parcel-source";

const LAYER_ID = "parcel-outline";

function ParcelLayer({
  map,
  data,
}) {
  useEffect(() => {
    if (!map || !data) return;

    addOrUpdateGeoJSONSource(
      map,
      SOURCE_ID,
      data
    );

    if (!map.getLayer(LAYER_ID)) {
      map.addLayer({
        id: LAYER_ID,
        type: "line",
        source: SOURCE_ID,
        paint: {
          "line-color": "#2563eb",
          "line-width": 3,
        },
      });
    }
  }, [map, data]);

  return null;
}

export default ParcelLayer;