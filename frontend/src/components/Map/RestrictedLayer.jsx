import { useEffect } from "react";

import {
  addOrUpdateGeoJSONSource,
} from "../../services/map";

const SOURCE_ID = "restricted-source";

const LAYER_ID = "restricted-fill";

function RestrictedLayer({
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
        type: "fill",
        source: SOURCE_ID,
        paint: {
          "fill-color": "#dc2626",
          "fill-opacity": 0.45,
        },
      });
    }
  }, [map, data]);

  return null;
}

export default RestrictedLayer;