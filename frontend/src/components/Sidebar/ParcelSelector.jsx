function ParcelSelector({
  parcels,
  value,
  onChange,
  loading,
}) {
  const features = parcels?.features || [];

  return (
    <div className="mb-6">
      <label
        className="block mb-2 font-semibold"
      >
        Select Parcel
      </label>

      <select
        value={value}
        onChange={(e) =>
          onChange(e.target.value)
        }
        disabled={loading}
        className="w-full border rounded-lg p-2"
      >
        <option value="">
          Select a parcel
        </option>

        {features.map((feature) => (
          <option
            key={feature.id}
            value={feature.properties.Prop_ID}
          >
            {feature.properties.Prop_ID}
          </option>
        ))}
      </select>
    </div>
  );
}

export default ParcelSelector;