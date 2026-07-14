import { useEffect } from "react";

import {
  addOrUpdateGeoJSONSource,
} from "../../services/map";

const SOURCE_ID = "buildable-source";

const LAYER_ID = "buildable-fill";

function BuildableLayer({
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
          "fill-color": "#16a34a",
          "fill-opacity": 0.5,
        },
      });
    }
  }, [map, data]);

  return null;
}

export default BuildableLayer;