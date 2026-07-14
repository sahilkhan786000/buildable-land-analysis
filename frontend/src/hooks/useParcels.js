import { useEffect, useState } from "react";

import {
  getLayers,
  getParcel,
  getParcels,
} from "../api/parcel";

export default function useParcels() {
  const [parcels, setParcels] = useState(null);

  const [layers, setLayers] = useState([]);

  const [selectedParcel, setSelectedParcel] = useState(null);

  const [loading, setLoading] = useState(false);

  const [error, setError] = useState(null);

  // ----------------------------------------------------
  // Load sample parcels
  // ----------------------------------------------------

  const loadParcels = async () => {
    try {
      setLoading(true);

      setError(null);

      const data = await getParcels();

      setParcels(data);
    } catch (err) {
      console.error(err);

      setError(err);
    } finally {
      setLoading(false);
    }
  };

  // ----------------------------------------------------
  // Load layers
  // ----------------------------------------------------

  const loadLayers = async () => {
    try {
      const data = await getLayers();

      setLayers(data.layers);
    } catch (err) {
      console.error(err);
    }
  };

  // ----------------------------------------------------
  // Load one parcel
  // ----------------------------------------------------

  const loadParcel = async (parcelId) => {
    try {
      setLoading(true);

      const data = await getParcel(parcelId);

      setSelectedParcel(data);

      return data;
    } catch (err) {
      console.error(err);

      setError(err);

      return null;
    } finally {
      setLoading(false);
    }
  };

  // ----------------------------------------------------

  useEffect(() => {
    loadParcels();

    loadLayers();
  }, []);

  return {
    parcels,

    layers,

    selectedParcel,

    loading,

    error,

    loadParcel,

    reloadParcels: loadParcels,
  };
}