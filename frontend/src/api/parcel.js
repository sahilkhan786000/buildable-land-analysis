import api from "./api";

/**
 * Fetch sample parcels.
 */
export const getParcels = async () => {
  const response = await api.get("/parcels");

  return response.data;
};

/**
 * Fetch one parcel by ID.
 */
export const getParcel = async (parcelId) => {
  const response = await api.get(
    `/parcels/${parcelId}`
  );

  return response.data;
};

/**
 * Fetch available GIS constraint layers.
 */
export const getLayers = async () => {
  const response = await api.get(
    "/parcels/layers"
  );

  return response.data;
};