import { useEffect, useState } from "react";

import Sidebar from "../components/Sidebar/Sidebar";
import MapView from "../components/Map/MapView";

import "maplibre-gl/dist/maplibre-gl.css";

import useParcels from "../hooks/useParcels";
import useAnalysis from "../hooks/useAnalysis";

function Home() {
  const {
    parcels,
    layers,
    loading: parcelLoading,
  } = useParcels();

  const {
    analysis,
    loading: analysisLoading,
    analyze,
  } = useAnalysis();

  // ------------------------------------------------------------
  // Selected Parcel
  // ------------------------------------------------------------

  const [selectedParcelId, setSelectedParcelId] =
    useState("");

  // ------------------------------------------------------------
  // Buffer Configuration
  // ------------------------------------------------------------

  const [buffers, setBuffers] = useState({});

  // ------------------------------------------------------------
  // Drawing Mode
  // ------------------------------------------------------------

  const [drawMode, setDrawMode] =
    useState("exclude");

  // ------------------------------------------------------------
  // Drawn Features
  // ------------------------------------------------------------

  const [drawFeatures, setDrawFeatures] =
    useState({

      exclude: [],

      restore: [],

    });

  // ------------------------------------------------------------
  // Initialize Default Buffers
  // ------------------------------------------------------------

  useEffect(() => {

    if (!layers.length) return;

    const defaults = {};

    layers.forEach((layer) => {

      defaults[layer.id] =
        layer.default_buffer;

    });

    setBuffers(defaults);

  }, [layers]);

  // ------------------------------------------------------------
  // Buffer Change
  // ------------------------------------------------------------

  const handleBufferChange = (
    layer,
    value,
  ) => {

    setBuffers((prev) => ({

      ...prev,

      [layer]: Number(value),

    }));

  };

  // ------------------------------------------------------------
  // Run Initial Analysis
  // ------------------------------------------------------------

  const handleRunAnalysis = async () => {

    if (!selectedParcelId) return;

    await analyze({

      parcelId: selectedParcelId,

      buffers,

    });

  };

  // ------------------------------------------------------------

  return (

    <div className="flex h-screen">

      <Sidebar

        parcels={parcels}

        layers={layers}

        selectedParcelId={
          selectedParcelId
        }

        buffers={buffers}

        analysis={analysis}

        drawMode={drawMode}

        loading={
          parcelLoading ||
          analysisLoading
        }

        onParcelChange={
          setSelectedParcelId
        }

        onBufferChange={
          handleBufferChange
        }

        onDrawModeChange={
          setDrawMode
        }

        onRunAnalysis={
          handleRunAnalysis
        }

      />

      <div className="flex-1">

        <MapView

          analysis={analysis}

          drawMode={drawMode}

          onDrawChange={
            setDrawFeatures
          }

        />

      </div>

    </div>

  );
}

export default Home;