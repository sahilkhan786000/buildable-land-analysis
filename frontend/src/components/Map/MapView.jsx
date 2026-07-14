import { useEffect, useRef, useState } from "react";
import maplibregl from "maplibre-gl";

import ParcelLayer from "./ParcelLayer";
import RestrictedLayer from "./RestrictedLayer";
import BuildableLayer from "./BuildableLayer";
import LayerLegend from "./LayerLegend";
import DrawControls from "./DrawControls";

function MapView({
  analysis,
  drawMode,
  onDrawChange,
}) {
  const containerRef = useRef(null);

  const [map, setMap] = useState(null);

  // ------------------------------------------------------------
  // Initialize Map
  // ------------------------------------------------------------

  useEffect(() => {
    if (map) return;

    const mapInstance = new maplibregl.Map({
      container: containerRef.current,

      style: "https://demotiles.maplibre.org/style.json",

      center: [-95.5, 31.8],

      zoom: 12,
    });

    mapInstance.addControl(
      new maplibregl.NavigationControl(),
      "top-right"
    );

    mapInstance.on("load", () => {
      setMap(mapInstance);
    });

    return () => {
      mapInstance.remove();
    };
  }, []);

  // ------------------------------------------------------------

  return (
    <div className="relative w-full h-full">

      <div
        ref={containerRef}
        className="absolute inset-0"
      />

      {map && (
        <>
          <ParcelLayer
            map={map}
            data={analysis?.parcel_geojson}
          />

          <RestrictedLayer
            map={map}
            data={analysis?.restricted_geojson}
          />

          <BuildableLayer
            map={map}
            data={analysis?.buildable_geojson}
          />

          <DrawControls
            map={map}
            mode={drawMode}
            onChange={onDrawChange}
          />
        </>
      )}

      <LayerLegend />

    </div>
  );
}

export default MapView;