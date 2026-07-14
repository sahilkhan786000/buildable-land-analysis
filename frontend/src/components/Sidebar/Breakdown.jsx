function Breakdown({ breakdown }) {
  if (!breakdown?.length) return null;

  return (
    <div>

      <h3 className="text-lg font-semibold mb-3">
        Layer Breakdown
      </h3>

      <div className="space-y-3">

        {breakdown.map((layer) => (

          <div
            key={layer.layer}
            className="border rounded-lg p-3"
          >

            <h4 className="font-medium">
              {layer.layer}
            </h4>

            <div className="text-sm mt-2 space-y-1">

              <div>
                Removed Area:
                {" "}
                {layer.removed_area.toFixed(2)} m²
              </div>

              <div>
                Percentage:
                {" "}
                {layer.percentage}%
              </div>

              <div>
                Features:
                {" "}
                {layer.feature_count}
              </div>

              <div>
                Buffer:
                {" "}
                {layer.buffer_distance} m
              </div>

            </div>

          </div>

        ))}

      </div>

    </div>
  );
}

export default Breakdown;