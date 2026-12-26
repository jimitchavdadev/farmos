import { useState } from "react";
import { apiPatch, apiPost } from "../lib/api";
import { enqueueMutation } from "../lib/offlineQueue";
import type { CropCycle, FieldItem, InputItem, WorkerTask } from "../types/farm";

interface Props {
  farmId: number;
  fields: FieldItem[];
  cycles: CropCycle[];
  inputs: InputItem[];
  tasks: WorkerTask[];
  offlineMode: boolean;
  onRefresh: () => void;
}

export function InventoryTasksPanel({
  farmId,
  fields,
  cycles,
  inputs,
  tasks,
  offlineMode,
  onRefresh,
}: Props) {
  const [inputName, setInputName] = useState("");
  const [qty, setQty] = useState("100");
  const [unitCost, setUnitCost] = useState("1.5");
  const [useInputId, setUseInputId] = useState(inputs[0]?.id ?? 0);
  const [useCycleId, setUseCycleId] = useState(cycles[0]?.id ?? 0);
  const [useQty, setUseQty] = useState("10");
  const [taskTitle, setTaskTitle] = useState("");
  const [error, setError] = useState("");

  async function addInput(e: React.FormEvent) {
    e.preventDefault();
    setError("");
    try {
      await apiPost("/inputs", {
        farm_id: farmId,
        name: inputName,
        category: "fertilizer",
        unit: "kg",
        quantity_on_hand: Number(qty),
        reorder_threshold: 25,
        unit_cost: Number(unitCost),
      });
      setInputName("");
      onRefresh();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to create input");
    }
  }

  async function applyUsage(e: React.FormEvent) {
    e.preventDefault();
    setError("");
    try {
      await apiPost("/inputs/usage", {
        input_id: Number(useInputId || inputs[0]?.id),
        crop_cycle_id: Number(useCycleId || cycles[0]?.id),
        quantity_used: Number(useQty),
        notes: "Logged from web dashboard",
      });
      onRefresh();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to apply input");
    }
  }

  async function createTask(e: React.FormEvent) {
    e.preventDefault();
    if (!fields[0]) return;
    setError("");
    try {
      await apiPost("/tasks", {
        field_id: fields[0].id,
        crop_cycle_id: cycles[0]?.id ?? null,
        title: taskTitle,
        due_date: new Date().toISOString().slice(0, 10),
        estimated_hours: 3,
        hourly_rate: 22,
      });
      setTaskTitle("");
      onRefresh();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to create task");
    }
  }

  async function completeTask(task: WorkerTask) {
    setError("");
    try {
      if (offlineMode) {
        await enqueueMutation("task_status", {
          task_id: task.id,
          status: "completed",
          actual_hours: task.estimated_hours,
        });
        onRefresh();
        return;
      }
      await apiPatch(`/tasks/${task.id}`, {
        status: "completed",
        actual_hours: task.estimated_hours,
      });
      onRefresh();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to complete task");
    }
  }

  return (
    <div style={{ display: "grid", gap: "1rem" }}>
      {error ? <div role="alert" className="error-banner">{error}</div> : null}
      <div className="two-col">
        <section className="card">
          <h2 style={{ marginTop: 0 }}>Input Inventory</h2>
          <table>
            <thead>
              <tr><th>Item</th><th>Category</th><th>On Hand</th><th>Unit Cost</th></tr>
            </thead>
            <tbody>
              {inputs.map((i) => {
                const low = i.quantity_on_hand <= i.reorder_threshold;
                return (
                  <tr key={i.id}>
                    <td><strong>{i.name}</strong></td>
                    <td>{i.category}</td>
                    <td>
                      {i.quantity_on_hand} {i.unit}{" "}
                      {low ? <span className="badge badge-warn">Low</span> : null}
                    </td>
                    <td>${i.unit_cost.toFixed(2)}</td>
                  </tr>
                );
              })}
            </tbody>
          </table>
          <form onSubmit={applyUsage} style={{ marginTop: "0.9rem", display: "grid", gap: "0.5rem" }}>
            <strong>Apply Input to Crop Cycle</strong>
            <select value={useInputId || inputs[0]?.id || ""} onChange={(e) => setUseInputId(Number(e.target.value))}>
              {inputs.map((i) => <option key={i.id} value={i.id}>{i.name}</option>)}
            </select>
            <select value={useCycleId || cycles[0]?.id || ""} onChange={(e) => setUseCycleId(Number(e.target.value))}>
              {cycles.map((c) => <option key={c.id} value={c.id}>{c.crop_name} ({c.season})</option>)}
            </select>
            <input type="number" step="0.1" value={useQty} onChange={(e) => setUseQty(e.target.value)} aria-label="Quantity used" />
            <button className="btn" type="submit" disabled={!inputs.length || !cycles.length}>Record Usage</button>
          </form>
        </section>

        <section className="card">
          <h2 style={{ marginTop: 0 }}>Worker Tasks & Labour</h2>
          <table>
            <thead>
              <tr><th>Task</th><th>Due</th><th>Status</th><th>Action</th></tr>
            </thead>
            <tbody>
              {tasks.map((t) => (
                <tr key={t.id}>
                  <td><strong>{t.title}</strong><div className="muted">{t.estimated_hours}h est</div></td>
                  <td>{t.due_date}</td>
                  <td><span className={`badge ${t.status === "completed" ? "badge-ok" : ""}`}>{t.status}</span></td>
                  <td>
                    {t.status !== "completed" ? (
                      <button type="button" className="btn btn-secondary" onClick={() => completeTask(t)}>
                        {offlineMode ? "Queue Done" : "Complete"}
                      </button>
                    ) : (
                      <span className="muted">{t.actual_hours}h</span>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
          <form onSubmit={createTask} style={{ marginTop: "0.9rem", display: "flex", gap: "0.5rem" }}>
            <input placeholder="New worker task title" required value={taskTitle} onChange={(e) => setTaskTitle(e.target.value)} />
            <button className="btn" type="submit">Assign</button>
          </form>
          <form onSubmit={addInput} style={{ marginTop: "0.9rem", display: "grid", gridTemplateColumns: "2fr 1fr 1fr auto", gap: "0.4rem" }}>
            <input placeholder="New stock item" required value={inputName} onChange={(e) => setInputName(e.target.value)} />
            <input type="number" value={qty} onChange={(e) => setQty(e.target.value)} aria-label="Initial qty" />
            <input type="number" step="0.01" value={unitCost} onChange={(e) => setUnitCost(e.target.value)} aria-label="Unit cost" />
            <button className="btn btn-secondary" type="submit">Stock+</button>
          </form>
        </section>
      </div>
    </div>
  );
}
