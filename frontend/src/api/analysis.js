import api from "./api";

/**
 * ------------------------------------------------------------
 * Run Initial Buildable Land Analysis
 * ------------------------------------------------------------
 */

export const runAnalysis = async (
  payload,
) => {

  const response = await api.post(

    "/analysis",

    payload,

  );

  return response.data;

};

/**
 * ------------------------------------------------------------
 * Apply User Edits
 * ------------------------------------------------------------
 */

export const editAnalysis = async (
  payload,
) => {

  const response = await api.post(

    "/edit",

    payload,

  );

  return response.data;

};