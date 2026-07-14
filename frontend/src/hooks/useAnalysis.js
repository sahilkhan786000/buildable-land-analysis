import { useState } from "react";

import { runAnalysis } from "../api/analysis";

export default function useAnalysis() {
  const [analysis, setAnalysis] = useState(null);

  const [loading, setLoading] = useState(false);

  const [error, setError] = useState(null);

  // ----------------------------------------------------
  // Run Analysis
  // ----------------------------------------------------

  const analyze = async ({
    parcelId,
    buffers,
  }) => {
    try {
      setLoading(true);

      setError(null);

      const payload = {
        parcel_id: parcelId,

        buffers,
      };

      const result = await runAnalysis(
        payload
      );

      setAnalysis(result);

      return result;
    } catch (err) {
      console.error(err);

      setError(err);

      return null;
    } finally {
      setLoading(false);
    }
  };

  // ----------------------------------------------------

  const clearAnalysis = () => {
    setAnalysis(null);
  };

  // ----------------------------------------------------

  return {
    analysis,

    loading,

    error,

    analyze,

    clearAnalysis,
  };
}