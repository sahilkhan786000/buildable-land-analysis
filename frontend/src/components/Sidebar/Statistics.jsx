function Statistics({ analysis }) {
  if (!analysis) return null;

  return (
    <div className="mb-6">
      <h3 className="text-lg font-semibold mb-3">
        Statistics
      </h3>

      <div className="space-y-2 text-sm">

        <div className="flex justify-between">
          <span>Parcel Area</span>
          <strong>
            {analysis.parcel_area.toFixed(2)} m²
          </strong>
        </div>

        <div className="flex justify-between">
          <span>Restricted Area</span>
          <strong>
            {analysis.restricted_area.toFixed(2)} m²
          </strong>
        </div>

        <div className="flex justify-between">
          <span>Buildable Area</span>
          <strong>
            {analysis.buildable_area.toFixed(2)} m²
          </strong>
        </div>

        <hr />

        <div className="flex justify-between">
          <span>Restricted</span>
          <strong>
            {analysis.restricted_percentage}%
          </strong>
        </div>

        <div className="flex justify-between">
          <span>Buildable</span>
          <strong>
            {analysis.buildable_percentage}%
          </strong>
        </div>

      </div>
    </div>
  );
}

export default Statistics;