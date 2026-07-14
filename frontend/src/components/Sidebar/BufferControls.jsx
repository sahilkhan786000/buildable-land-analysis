function BufferControls({
  layers,
  buffers,
  onChange,
}) {
  return (
    <div className="mb-6">
      <h3 className="font-semibold mb-4">
        Buffer Distances (meters)
      </h3>

      {layers.map((layer) => (
        <div
          key={layer.id}
          className="mb-4"
        >
          <label className="block mb-1">
            {layer.display_name}
          </label>

          <input
            type="number"
            min="0"
            value={
              buffers[layer.id] ?? 0
            }
            onChange={(e) =>
              onChange(
                layer.id,
                e.target.value
              )
            }
            className="w-full border rounded p-2"
          />
        </div>
      ))}
    </div>
  );
}

export default BufferControls;