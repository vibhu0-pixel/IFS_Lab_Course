// The map (Leaflet): the sub-basins, darker blue = more forecast rain; the rivers; the dam and the river loggers.
import { useEffect, useRef } from "react";
import L from "leaflet";
import "leaflet/dist/leaflet.css";

const getJson = (address) => fetch(address).then((answer) => answer.json());

export default function BasinMap() {
  const box = useRef(null);

  useEffect(() => {
    const map = L.map(box.current);
    L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", {
      attribution: "© OpenStreetMap",
    }).addTo(map);

    // ask the API for the four things at once, then draw them in order: sub-basins, rivers, places on top
    Promise.all([
      getJson("/api/maps/subbasins"),
      getJson("/api/forecast-rain"),
      getJson("/api/maps/rivers"),
      getJson("/api/maps/places"),
    ]).then(([subbasins, rain, rivers, places]) => {
      const mm = {};
      rain.forEach((row) => (mm[row.subbasin] = row.rain_mm));     // sub-basin number -> mm
      const least = Math.min(...rain.map((row) => row.rain_mm));
      const most = Math.max(...rain.map((row) => row.rain_mm));

      const basins = L.geoJSON(subbasins, {
        style: (sb) => ({
          color: "#1f4e79",
          weight: 1,
          fillColor: "#1f77b4",
          fillOpacity: 0.1 + 0.8 * (mm[sb.properties.subbasin] - least) / (most - least),   // light = least, dark = most
        }),
        onEachFeature: (sb, shape) =>
          shape.bindTooltip("Sub-basin " + sb.properties.subbasin + ": " + mm[sb.properties.subbasin] + " mm"),
      }).addTo(map);

      L.geoJSON(rivers, { style: { color: "#2b8cbe", weight: 2 } }).addTo(map);

      L.geoJSON(places, {
        pointToLayer: (place, where) => L.circleMarker(where, { radius: 7, color: "#b30000", fillOpacity: 0.9 }),
        onEachFeature: (place, dot) => dot.bindTooltip(place.properties.place),
      }).addTo(map);

      map.fitBounds(basins.getBounds());
    });
  }, []);

  return <div ref={box} className="map-area" />;
}
