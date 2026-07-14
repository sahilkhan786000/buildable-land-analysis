import { useEffect, useRef } from "react";
import MapboxDraw from "@mapbox/mapbox-gl-draw";

function DrawControls({
  map,
  mode,
  onChange,
}) {
  const drawRef = useRef(null);

  // ------------------------------------------------------------
  // Initialize Draw Control
  // ------------------------------------------------------------

  useEffect(() => {
    if (!map) return;

    if (drawRef.current) return;

    const draw = new MapboxDraw({
      displayControlsDefault: false,

      controls: {
        polygon: true,
        trash: true,
      },
    });

    const initializeDraw = () => {
      if (drawRef.current) return;

      map.addControl(draw);

      drawRef.current = draw;

      // ----------------------------------------------------------

      const syncFeatures = () => {
        const collection = draw.getAll();

        if (!collection) return;

        const exclude = [];
        const restore = [];

        collection.features.forEach((feature) => {
          if (
            feature.properties?.mode ===
            "restore"
          ) {
            restore.push(feature);
          } else {
            exclude.push(feature);
          }
        });

        onChange({
          exclude,
          restore,
        });
      };

      // ----------------------------------------------------------

      const handleCreate = (event) => {
        event.features.forEach((feature) => {
          draw.setFeatureProperty(
            feature.id,
            "mode",
            mode
          );
        });

        syncFeatures();
      };

      const handleUpdate = () => {
        syncFeatures();
      };

      const handleDelete = () => {
        syncFeatures();
      };

      // ----------------------------------------------------------

      map.on(
        "draw.create",
        handleCreate
      );

      map.on(
        "draw.update",
        handleUpdate
      );

      map.on(
        "draw.delete",
        handleDelete
      );

      drawRef.current._cleanup = () => {
        map.off(
          "draw.create",
          handleCreate
        );

        map.off(
          "draw.update",
          handleUpdate
        );

        map.off(
          "draw.delete",
          handleDelete
        );
      };
    };

    // ----------------------------------------------------------

    if (map.loaded()) {
      initializeDraw();
    } else {
      map.once(
        "load",
        initializeDraw
      );
    }

    // ----------------------------------------------------------

    return () => {
      if (
        drawRef.current?._cleanup
      ) {
        drawRef.current._cleanup();
      }

      if (
        drawRef.current &&
        map.hasControl(draw)
      ) {
        map.removeControl(draw);
      }

      drawRef.current = null;
    };
  }, [map, onChange, mode]);

  // ------------------------------------------------------------
  // Switch Editing Mode
  // ------------------------------------------------------------

  useEffect(() => {
    if (!drawRef.current) return;

    try {
      drawRef.current.changeMode(
        "simple_select"
      );
    } catch (error) {
      console.warn(
        "Unable to switch draw mode:",
        error
      );
    }
  }, [mode]);

  return null;
}

export default DrawControls;