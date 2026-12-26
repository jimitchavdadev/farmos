import { useState } from "react";
import { apiPatch, apiPost } from "../lib/api";
import type { CropCycle, FieldItem } from "../types/farm";

interface Props {
  fields: FieldItem[];
  cycles: CropCycle[];
  onRefresh: () => void;
}

const STAGES = ["planned", "planted", "vegetative", "flowering", "ripening", "harvested"];

export function CropCalendarPanel({ fields, cycles, onRefresh }: Props) {
  const [fieldId, setFieldId] = useState(fields[0]?.id ?? 0);
  const [cropName, setCropName] = useState("");
  const [season, setSeason] = useState("2026-Summer");
  const [plantingDate, setPlantingDate] = useState("2026-05-01");
  const [expectedHarvestDate, setExpectedHarvestDate] = useState("2026-09-15");
  const [targetYieldKg, setTargetYieldKg] = useState("50000");
  const [error, setError] = useState("");

  const fieldNames = new Map(fields.map((f) => [f.id, f.name]));

  async function handleCreateCycle(e: React.FormEvent) {
    e.preventDefault();
    setError("");
    try {
      await apiPost("/crop-cycles", {
        field_id: Number(fieldId || fields[0]?.id),
        crop_name: cropName,
        variety: "Standard",
        season,
        planting_date: plantingDate,
        expected_harvest_date: expectedHarvestDate,
        target_yield_kg: Number(targetYieldKg),
      });
      setCropName("");
      onRefresh();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not create crop cycle");
    }
  }

  async function advanceStage(cycle: CropCycle) {
    setError("");
    try {
      const idx = STAGES.indexOf(cycle.stage);
      const next = STAGES[Math.min(idx + 1, STAGES.length - 1)];
      await apiPatch(`/crop-cycles/${cycle.id}/stage`, { stage: next });
      onRefresh();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not advance crop stage");
    }
  }

  return (
    <div className="two-col">
      <section className="card">
        <h2 style={{ marginTop: 0 }}>Crop Calendar & Growth Stages</h2>
        {cycles.length === 0 ? (
          <p className="muted">No crop cycles scheduled.</p>
        ) : (
          <table>
            <thead>
              <tr>
                <th>Field</th>
                <th>Crop</th>
                <th>Window</th>
                <th>Stage</th>
                <th>Action</th>
              </tr>
            </thead>
            <tbody>
              {cycles.map((c) => (
                <tr key={c.id}>
                  <td>{fieldNames.get(c.field_id) ?? `Field #${c.field_id}`}</td>
                  <td>
                    <strong>{c.crop_name}</strong>
                    <div className="muted">{c.season}</div>
                  </td>
                  <td>{c.planting_date} → {c.expected_harvest_date}</td>
                  <td>
                    <span className={`badge ${c.status === "completed" ? "badge-ok" : ""}`}>
                      {c.stage}
                    </span>
                  </td>
                  <td>
                    {c.stage !== "harvested" ? (
                      <button
                        type="button"
                        className="btn btn-secondary"
                        onClick={() => advanceStage(c)}
                      >
                        Advance Stage
                      </button>
                    ) : (
                      <span className="muted">Done</span>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </section>

      <section className="card">
        <h2 style={{ marginTop: 0 }}>Schedule Crop Cycle</h2>
        {error ? <div role="alert" className="error-banner">{error}</div> : null}
        <form onSubmit={handleCreateCycle}>
          <div className="form-row">
            <div>
              <label htmlFor="c-field">Field</label>
              <select
                id="c-field"
                value={fieldId || fields[0]?.id || ""}
                onChange={(e) => setFieldId(Number(e.target.value))}
              >
                {fields.map((f) => (
                  <option key={f.id} value={f.id}>{f.name}</option>
                ))}
              </select>
            </div>
            <div>
              <label htmlFor="c-crop">Crop Name</label>
              <input id="c-crop" required value={cropName} onChange={(e) => setCropName(e.target.value)} />
            </div>
            <div>
              <label htmlFor="c-season">Season</label>
              <input id="c-season" required value={season} onChange={(e) => setSeason(e.target.value)} />
            </div>
            <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: "0.5rem" }}>
              <div>
                <label htmlFor="c-plant">Planting</label>
                <input id="c-plant" type="date" value={plantingDate} onChange={(e) => setPlantingDate(e.target.value)} />
              </div>
              <div>
                <label htmlFor="c-harv">Expected Harvest</label>
                <input id="c-harv" type="date" value={expectedHarvestDate} onChange={(e) => setExpectedHarvestDate(e.target.value)} />
              </div>
            </div>
            <div>
              <label htmlFor="c-target">Target Yield (kg)</label>
              <input id="c-target" type="number" value={targetYieldKg} onChange={(e) => setTargetYieldKg(e.target.value)} />
            </div>
          </div>
          <button className="btn" type="submit" disabled={fields.length === 0}>
            Schedule Cycle
          </button>
        </form>
      </section>
    </div>
  );
}
