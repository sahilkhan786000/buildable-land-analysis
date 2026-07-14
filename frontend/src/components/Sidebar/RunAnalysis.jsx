function RunAnalysisButton({
  onClick,
  loading,
  disabled,
}) {
  return (
    <button
      onClick={onClick}
      disabled={
        disabled || loading
      }
      className="w-full bg-blue-600 text-white rounded-lg py-3 hover:bg-blue-700 disabled:bg-gray-400"
    >
      {loading
        ? "Running Analysis..."
        : "Run Analysis"}
    </button>
  );
}

export default RunAnalysisButton;