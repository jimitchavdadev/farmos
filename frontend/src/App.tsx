import { useCallback, useEffect, useState } from "react";
import { AuthPanel } from "./components/AuthPanel";
import { CropCalendarPanel } from "./components/CropCalendarPanel";
import { FieldMapPanel } from "./components/FieldMapPanel";
import { FinanceHarvestPanel } from "./components/FinanceHarvestPanel";
import { InventoryTasksPanel } from "./components/InventoryTasksPanel";
import { apiPost, fetchWorkspaceData, getMe, getToken, setToken, syncBatch } from "./lib/api";
import { clearMutations, getPendingMutations } from "./lib/offlineQueue";
import type {
  CropCycle, Expense, Farm, FarmPerformance, FieldItem, HarvestRecord, InputItem, User, WorkerTask,
} from "./types/farm";

type TabKey = "map" | "calendar" | "ops" | "finance";

export function App() {
  const [user, setUser] = useState<User | null>(null);
  const [tab, setTab] = useState<TabKey>("map");
  const [farms, setFarms] = useState<Farm[]>([]);
  const [fields, setFields] = useState<FieldItem[]>([]);
  const [cycles, setCycles] = useState<CropCycle[]>([]);
  const [inputs, setInputs] = useState<InputItem[]>([]);
  const [tasks, setTasks] = useState<WorkerTask[]>([]);
  const [expenses, setExpenses] = useState<Expense[]>([]);
  const [harvests, setHarvests] = useState<HarvestRecord[]>([]);
  const [perf, setPerf] = useState<FarmPerformance | null>(null);
  const [pendingCount, setPendingCount] = useState(0);
  const [offlineMode, setOfflineMode] = useState(false);
  const [notice, setNotice] = useState("");
  const [error, setError] = useState("");
  const [farmName, setFarmName] = useState("");

  const refresh = useCallback(async () => {
    setError("");
    const pending = await getPendingMutations();
    setPendingCount(pending.length);
    if (!getToken()) return;
    try {
      const data = await fetchWorkspaceData();
      setFarms(data.farms);
      setFields(data.fields);
      setCycles(data.cycles);
      setInputs(data.inputs);
      setTasks(data.tasks);
      setExpenses(data.expenses);
      setHarvests(data.harvests);
      setPerf(data.performance);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load FarmOS workspace");
    }
  }, []);

  useEffect(() => {
    if (!getToken()) return;
    getMe().then((u) => { setUser(u); return refresh(); }).catch(() => setToken(null));
  }, [refresh]);

  async function handleFlushSync() {
    setError("");
    const pending = await getPendingMutations();
    if (!pending.length) return;
    try {
      const res = await syncBatch(pending);
      const failedIds = new Set(res.errors.map((e) => e.split(":")[0]?.trim()));
      const succeededIds = pending
        .map((m) => m.client_mutation_id)
        .filter((id) => !failedIds.has(id));
      if (succeededIds.length > 0) {
        await clearMutations(succeededIds);
      }
      if (res.errors.length > 0) {
        setError(`Sync partially failed (${res.errors.length} errors): ${res.errors.join("; ")}`);
      }
      setNotice(`Synced ${res.applied} mutations (${res.duplicates_skipped} duplicates skipped).`);
      await refresh();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Offline sync failed");
    }
  }

  async function handleCreateFirstFarm(e: React.FormEvent) {
    e.preventDefault();
    setError("");
    try {
      await apiPost("/farms", { name: farmName, region: "Central Valley" });
      setFarmName("");
      await refresh();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to create farm");
    }
  }

  if (!user) return <AuthPanel onAuthenticated={(u) => { setUser(u); refresh(); }} />;

  const activeFarm = farms[0];

  return (
    <div className="shell">
      <a href="#main-content" className="skip-link">Skip to main content</a>
      <header className="topbar">
        <div>
          <strong>FarmOS</strong>{" "}
          <span style={{ opacity: 0.85 }}>| {activeFarm ? activeFarm.name : "No Farm Selected"}</span>
        </div>
        <div style={{ display: "flex", gap: "0.5rem", alignItems: "center", flexWrap: "wrap" }}>
          <button type="button" className="btn btn-secondary" onClick={() => setOfflineMode(!offlineMode)}>
            {offlineMode ? "Offline Queue: ON" : "Online Mode"}
          </button>
          {pendingCount > 0 ? (
            <button type="button" className="btn" onClick={handleFlushSync}>
              Sync {pendingCount} Queued
            </button>
          ) : null}
          <span>{user.full_name} ({user.role})</span>
          <button type="button" className="btn btn-secondary" onClick={() => { setToken(null); setUser(null); }}>
            Sign out
          </button>
        </div>
      </header>

      <main id="main-content">
        {error ? <div role="alert" className="error-banner">{error}</div> : null}
        {notice ? <div role="status" className="ok-banner">{notice}</div> : null}

        {!activeFarm ? (
          <section className="card">
            <h1 style={{ marginTop: 0 }}>Create Your First Farm</h1>
            <form onSubmit={handleCreateFirstFarm} style={{ display: "flex", gap: "0.5rem" }}>
              <input placeholder="Farm name" required value={farmName} onChange={(e) => setFarmName(e.target.value)} />
              <button className="btn" type="submit">Create Farm</button>
            </form>
          </section>
        ) : (
          <>
            {perf ? (
              <section className="grid" style={{ marginBottom: "1rem" }} aria-label="Farm KPIs">
                <div className="card"><div className="muted">Mapped Area</div><div className="kpi-val">{perf.total_area_ha} ha</div></div>
                <div className="card"><div className="muted">Active Crop Cycles</div><div className="kpi-val">{perf.active_cycles}</div></div>
                <div className="card"><div className="muted">Total Expenses</div><div className="kpi-val">${perf.total_expenses.toFixed(2)}</div></div>
                <div className="card"><div className="muted">Gross Margin</div><div className="kpi-val">${perf.gross_margin.toFixed(2)}</div></div>
              </section>
            ) : null}

            <nav className="tabs" role="tablist" aria-label="Farm workspaces">
              <button type="button" role="tab" aria-selected={tab === "map"} className="tab-btn" onClick={() => setTab("map")}>Fields & Map</button>
              <button type="button" role="tab" aria-selected={tab === "calendar"} className="tab-btn" onClick={() => setTab("calendar")}>Crop Calendar</button>
              <button type="button" role="tab" aria-selected={tab === "ops"} className="tab-btn" onClick={() => setTab("ops")}>Inputs & Tasks</button>
              <button type="button" role="tab" aria-selected={tab === "finance"} className="tab-btn" onClick={() => setTab("finance")}>Finance & Harvests</button>
            </nav>

            {tab === "map" ? <FieldMapPanel farmId={activeFarm.id} fields={fields} onRefresh={refresh} /> : null}
            {tab === "calendar" ? <CropCalendarPanel fields={fields} cycles={cycles} onRefresh={refresh} /> : null}
            {tab === "ops" ? (
              <InventoryTasksPanel
                farmId={activeFarm.id}
                fields={fields}
                cycles={cycles}
                inputs={inputs}
                tasks={tasks}
                offlineMode={offlineMode}
                onRefresh={refresh}
              />
            ) : null}
            {tab === "finance" ? (
              <FinanceHarvestPanel
                farmId={activeFarm.id}
                fields={fields}
                cycles={cycles}
                expenses={expenses}
                harvests={harvests}
                performance={perf}
                offlineMode={offlineMode}
                onRefresh={refresh}
              />
            ) : null}
          </>
        )}
      </main>
    </div>
  );
}
