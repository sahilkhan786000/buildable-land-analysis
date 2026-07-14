import ParcelSelector from "./ParcelSelector";
import BufferControls from "./BufferControls";
import DrawModeSelector from "./DrawModeSelector";
import RunAnalysisButton from "./RunAnalysis";
import Statistics from "./Statistics";
import Breakdown from "./Breakdown";

function Sidebar({
  parcels,
  layers,
  selectedParcelId,
  buffers,
  analysis,
  drawMode,
  loading,
  onParcelChange,
  onBufferChange,
  onDrawModeChange,
  onRunAnalysis,
}) {
  return (
    <aside
      className="
        w-[360px]
        h-screen
        overflow-y-auto
        border-r
        bg-white
        p-5
      "
    >
      <h1
        className="
          text-2xl
          font-bold
          mb-6
        "
      >
        Buildable Land
      </h1>

      <ParcelSelector
        parcels={parcels}
        value={selectedParcelId}
        loading={loading}
        onChange={onParcelChange}
      />

      <BufferControls
        layers={layers}
        buffers={buffers}
        onChange={onBufferChange}
      />

      <DrawModeSelector
        mode={drawMode}
        onChange={onDrawModeChange}
      />

      <RunAnalysisButton
        loading={loading}
        disabled={!selectedParcelId}
        onClick={onRunAnalysis}
      />

      <div className="mt-8">

        <Statistics
          analysis={analysis}
        />

        <Breakdown
          breakdown={analysis?.breakdown}
        />

      </div>

    </aside>
  );
}

export default Sidebar;