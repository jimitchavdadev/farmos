import { useState } from "react";
import { apiPost } from "../lib/api";
import { enqueueMutation } from "../lib/offlineQueue";
import type { CropCycle, Expense, FarmPerformance, FieldItem, HarvestRecord } from "../types/farm";

interface Props {
  farmId: number;
  fields: FieldItem[];
  cycles: CropCycle[];
  expenses: Expense[];
  harvests: HarvestRecord[];
  performance: FarmPerformance | null;
  offlineMode: boolean;
  onRefresh: () => void;
}

export function FinanceHarvestPanel({
  farmId,
  fields,
  cycles,
  expenses,
  harvests,
  performance,
  offlineMode,
  onRefresh,
}: Props) {
  const [desc, setDesc] = useState("");
  const [amount, setAmount] = useState("250");
  const [category, setCategory] = useState("machinery");
  const [qtyKg, setQtyKg] = useState("12000");
  const [cycleId, setCycleId] = useState(cycles[0]?.id ?? 0);
  const [error, setError] = useState("");

  async function addExpense(e: React.FormEvent) {
    e.preventDefault();
    setError("");
    const payload = {
      farm_id: farmId,
      field_id: fields[0]?.id ?? null,
      category,
      description: desc,
      amount: Number(amount),
      incurred_at: new Date().toISOString().slice(0, 10),
    };
    try {
      if (offlineMode) {
        await enqueueMutation("expense", payload);
      } else {
        await apiPost("/expenses", payload);
      }
      setDesc("");
      onRefresh();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to log expense");
    }
  }

  async function recordHarvest(e: React.FormEvent) {
    e.preventDefault();
    setError("");
    const activeCycle = cycles.find((c) => c.id === Number(cycleId || cycles[0]?.id));
    if (!activeCycle) return;
    const payload = {
      crop_cycle_id: activeCycle.id,
      field_id: activeCycle.field_id,
      quantity_kg: Number(qtyKg),
      quality_grade: "A",
      moisture_pct: 13.0,
      unit_price: 0.48,
      storage_lot: "SILO-MAIN",
      harvested_at: new Date().toISOString().slice(0, 10),
    };
    try {
      if (offlineMode) {
        await enqueueMutation("harvest", payload);
      } else {
        await apiPost("/harvests", payload);
      }
      onRefresh();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to record harvest");
    }
  }

  return (
    <div style={{ display: "grid", gap: "1rem" }}>
      {error ? <div role="alert" className="error-banner">{error}</div> : null}
      {performance ? (
        <section className="card">
          <h2 style={{ marginTop: 0 }}>Field Profitability Breakdown</h2>
          <table>
            <thead>
              <tr><th>Field</th><th>Area (ha)</th><th>Expenses</th><th>Revenue</th><th>Margin</th></tr>
            </thead>
            <tbody>
              {performance.field_performance.map((fp) => (
                <tr key={fp.field_id}>
                  <td>{fp.field_name}</td>
                  <td>{fp.area_ha}</td>
                  <td>${fp.expenses.toFixed(2)}</td>
                  <td>${fp.revenue.toFixed(2)}</td>
                  <td><strong>${fp.margin.toFixed(2)}</strong></td>
                </tr>
              ))}
            </tbody>
          </table>
        </section>
      ) : null}

      <div className="two-col">
        <section className="card">
          <h2 style={{ marginTop: 0 }}>Expense Ledger</h2>
          <form onSubmit={addExpense} style={{ display: "grid", gridTemplateColumns: "1fr 2fr 1fr auto", gap: "0.4rem", marginBottom: "0.75rem" }}>
            <select value={category} onChange={(e) => setCategory(e.target.value)} aria-label="Expense category">
              <option value="machinery">Machinery</option>
              <option value="irrigation">Irrigation</option>
              <option value="labour">Labour</option>
              <option value="other">Other</option>
            </select>
            <input placeholder="Description" required value={desc} onChange={(e) => setDesc(e.target.value)} />
            <input type="number" step="0.01" required value={amount} onChange={(e) => setAmount(e.target.value)} aria-label="Amount" />
            <button className="btn" type="submit">{offlineMode ? "Queue" : "Add"}</button>
          </form>
          <table>
            <thead><tr><th>Date</th><th>Category</th><th>Description</th><th>Amount</th></tr></thead>
            <tbody>
              {expenses.slice(0, 8).map((ex) => (
                <tr key={ex.id}>
                  <td>{ex.incurred_at}</td>
                  <td><span className="badge">{ex.category}</span></td>
                  <td>{ex.description}</td>
                  <td>${ex.amount.toFixed(2)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </section>

        <section className="card">
          <h2 style={{ marginTop: 0 }}>Harvest Records</h2>
          <form onSubmit={recordHarvest} style={{ display: "grid", gridTemplateColumns: "2fr 1fr auto", gap: "0.4rem", marginBottom: "0.75rem" }}>
            <select value={cycleId || cycles[0]?.id || ""} onChange={(e) => setCycleId(Number(e.target.value))} aria-label="Crop cycle">
              {cycles.map((c) => <option key={c.id} value={c.id}>{c.crop_name} ({c.season})</option>)}
            </select>
            <input type="number" required value={qtyKg} onChange={(e) => setQtyKg(e.target.value)} aria-label="Quantity kg" />
            <button className="btn" type="submit" disabled={!cycles.length}>Log Harvest</button>
          </form>
          <table>
            <thead><tr><th>Date</th><th>Lot</th><th>Qty (kg)</th><th>Grade</th></tr></thead>
            <tbody>
              {harvests.map((h) => (
                <tr key={h.id}>
                  <td>{h.harvested_at}</td>
                  <td>{h.storage_lot}</td>
                  <td>{h.quantity_kg.toLocaleString()}</td>
                  <td><span className="badge badge-ok">{h.quality_grade}</span></td>
                </tr>
              ))}
            </tbody>
          </table>
        </section>
      </div>
    </div>
  );
}
