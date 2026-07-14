function DrawModeSelector({
  mode,
  onChange,
}) {
  return (
    <div className="mb-6">

      <h3 className="text-lg font-semibold mb-3">
        Drawing Mode
      </h3>

      <div className="grid grid-cols-2 gap-2">

        <button
          onClick={() =>
            onChange("exclude")
          }
          className={`
            rounded-lg
            border
            p-3
            transition

            ${
              mode === "exclude"
                ? "bg-red-600 text-white border-red-600"
                : "bg-white hover:bg-gray-100"
            }
          `}
        >
          Exclude
        </button>

        <button
          onClick={() =>
            onChange("restore")
          }
          className={`
            rounded-lg
            border
            p-3
            transition

            ${
              mode === "restore"
                ? "bg-green-600 text-white border-green-600"
                : "bg-white hover:bg-gray-100"
            }
          `}
        >
          Restore
        </button>

      </div>

    </div>
  );
}

export default DrawModeSelector;