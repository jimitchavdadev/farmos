import { useState } from "react";
import { apiPost } from "../lib/api";
import type { FieldItem } from "../types/farm";

interface Props {
  farmId: number;
  fields: FieldItem[];
  onRefresh: () => void;
}

function projectPolygon(coords: number[][], bounds: { minX: number; maxX: number; minY: number; maxY: number }) {
  const w = 360;
  const h = 210;
  const pad = 18;
  const spanX = Math.max(bounds.maxX - bounds.minX, 0.001);
  const spanY = Math.max(bounds.maxY - bounds.minY, 0.001);
  return coords
    .map(([lng, lat]) => {
      const x = pad + ((lng - bounds.minX) / spanX) * (w - pad * 2);
      const y = h - pad - ((lat - bounds.minY) / spanY) * (h - pad * 2);
      return `${x.toFixed(1)},${y.toFixed(1)}`;
    })
    .join(" ");
}

export function FieldMapPanel({ farmId, fields, onRefresh }: Props) {
  const [name, setName] = useState("");
  const [soilType, setSoilType] = useState("Clay Loam");
  const [lat, setLat] = useState("38.546");
  const [lng, setLng] = useState("-121.742");
  const [span, setSpan] = useState("0.004");
  const [selectedId, setSelectedId] = useState<number | null>(fields[0]?.id ?? null);
  const [error, setError] = useState("");

  const allPts = fields.flatMap((f) => f.boundary_geojson.coordinates[0] ?? []);
  const bounds = allPts.length
    ? {
        minX: Math.min(...allPts.map((p) => p[0])),
        maxX: Math.max(...allPts.map((p) => p[0])),
        minY: Math.min(...allPts.map((p) => p[1])),
        maxY: Math.max(...allPts.map((p) => p[1])),
      }
    : { minX: -121.75, maxX: -121.73, minY: 38.54, maxY: 38.55 };

  async function handleAddField(e: React.FormEvent) {
    e.preventDefault();
    setError("");
    const x = Number(lng);
    const y = Number(lat);
    const d = Number(span);
    try {
      await apiPost("/fields", {
        farm_id: farmId,
        name,
        soil_type: soilType,
        boundary_geojson: {
          type: "Polygon",
          coordinates: [[[x, y], [x + d, y], [x + d, y + d], [x, y + d], [x, y]]],
        },
      });
      setName("");
      onRefresh();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not add field");
    }
  }

  return (
    <div className="two-col">
      <section className="card" aria-label="GeoJSON Field Map">
        <h2 style={{ marginTop: 0 }}>Field Parcel Map (PostGIS GeoJSON)</h2>
        {fields.length === 0 ? (
          <p className="muted">No fields registered yet. Add a parcel boundary to inspect hectares.</p>
        ) : (
          <svg
            viewBox="0 0 360 210"
            role="img"
            aria-label="Interactive field boundary map"
            style={{ width: "100%", background: "#eae6da", borderRadius: 10, border: "1px solid var(--border)" }}
          >
            {fields.map((f, idx) => {
              const ring = f.boundary_geojson.coordinates[0] ?? [];
              const pts = projectPolygon(ring, bounds);
              const isSelected = selectedId === f.id;
              return (
                <g key={f.id} onClick={() => setSelectedId(f.id)} style={{ cursor: "pointer" }}>
                  <polygon
                    points={pts}
                    fill={isSelected ? "#2d6a4f" : idx % 2 === 0 ? "#52b788" : "#74c69d"}
                    fillOpacity={0.72}
                    stroke="#1b4332"
                    strokeWidth={isSelected ? 2.5 : 1.5}
                  />
                </g>
              );
            })}
          </svg>
        )}
        <div style={{ marginTop: "0.75rem", display: "grid", gap: "0.5rem" }}>
          {fields.map((f) => (
            <button
              key={f.id}
              type="button"
              className="btn btn-secondary"
              style={{ display: "flex", justifyContent: "space-between" }}
              onClick={() => setSelectedId(f.id)}
            >
              <span>{f.name} ({f.soil_type})</span>
              <strong>{f.area_ha} ha</strong>
            </button>
          ))}
        </div>
      </section>

      <section className="card" aria-label="Register Field">
        <h2 style={{ marginTop: 0 }}>Register Field Boundary</h2>
        {error ? <div role="alert" className="error-banner">{error}</div> : null}
        <form onSubmit={handleAddField}>
          <div className="form-row">
            <div>
              <label htmlFor="field-name">Field Name</label>
              <input id="field-name" required value={name} onChange={(e) => setName(e.target.value)} />
            </div>
            <div>
              <label htmlFor="soil-type">Soil Type</label>
              <input id="soil-type" required value={soilType} onChange={(e) => setSoilType(e.target.value)} />
            </div>
            <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr 1fr", gap: "0.5rem" }}>
              <div>
                <label htmlFor="f-lat">SW Lat</label>
                <input id="f-lat" value={lat} onChange={(e) => setLat(e.target.value)} />
              </div>
              <div>
                <label htmlFor="f-lng">SW Lng</label>
                <input id="f-lng" value={lng} onChange={(e) => setLng(e.target.value)} />
              </div>
              <div>
                <label htmlFor="f-span">Deg Span</label>
                <input id="f-span" value={span} onChange={(e) => setSpan(e.target.value)} />
              </div>
            </div>
          </div>
          <button className="btn" type="submit">Add Field Polygon</button>
        </form>
      </section>
    </div>
  );
}
