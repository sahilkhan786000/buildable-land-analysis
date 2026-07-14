export function addOrUpdateGeoJSONSource(
  map,
  sourceId,
  data
) {
  if (!map || !data) return;

  const source = map.getSource(sourceId);

  if (source) {
    source.setData(data);
    return;
  }

  map.addSource(sourceId, {
    type: "geojson",
    data,
  });
}

export function removeLayerIfExists(
  map,
  layerId
) {
  if (map.getLayer(layerId)) {
    map.removeLayer(layerId);
  }
}

export function removeSourceIfExists(
  map,
  sourceId
) {
  if (map.getSource(sourceId)) {
    map.removeSource(sourceId);
  }
}