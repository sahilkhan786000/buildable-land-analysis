function LayerLegend() {
  return (
    <div
      className="
        absolute
        bottom-4
        left-4
        bg-white
        rounded-lg
        shadow-lg
        p-4
        text-sm
      "
    >
      <h3 className="font-semibold mb-2">
        Legend
      </h3>

      <div className="flex items-center mb-2">
        <div
          className="w-4 h-4 mr-2"
          style={{
            background: "#22c55e",
          }}
        />
        Buildable Area
      </div>

      <div className="flex items-center mb-2">
        <div
          className="w-4 h-4 mr-2"
          style={{
            background: "#ef4444",
          }}
        />
        Restricted Area
      </div>

      <div className="flex items-center">
        <div
          className="w-4 h-1 mr-2"
          style={{
            background: "#2563eb",
          }}
        />
        Parcel Boundary
      </div>
    </div>
  );
}

export default LayerLegend;