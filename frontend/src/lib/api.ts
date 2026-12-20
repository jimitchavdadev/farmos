import type {
  CropCycle,
  Expense,
  Farm,
  FarmPerformance,
  FieldItem,
  HarvestRecord,
  InputItem,
  User,
  WorkerTask,
} from "../types/farm";
import type { OfflineMutation } from "./offlineQueue";

const API_BASE = import.meta.env.VITE_API_BASE_URL || "http://localhost:8101/api/v1";

export function getToken(): string | null {
  return localStorage.getItem("farmos_token");
}

export function setToken(token: string | null): void {
  if (token) {
    localStorage.setItem("farmos_token", token);
  } else {
    localStorage.removeItem("farmos_token");
  }
}

async function request<T>(path: string, init: RequestInit = {}): Promise<T> {
  const token = getToken();
  const headers = new Headers(init.headers);
  if (token) headers.set("Authorization", `Bearer ${token}`);
  if (!(init.body instanceof FormData) && !(init.body instanceof URLSearchParams)) {
    headers.set("Content-Type", "application/json");
  }

  const res = await fetch(`${API_BASE}${path}`, { ...init, headers });
  if (!res.ok) {
    const body = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(body.detail || `Request failed (${res.status})`);
  }
  return res.json() as Promise<T>;
}

export async function login(email: string, password: string): Promise<{ access_token: string; user: User }> {
  const body = new URLSearchParams({ username: email, password });
  return request("/auth/login", { method: "POST", body });
}

export async function register(email: string, full_name: string, password: string, role = "manager"): Promise<User> {
  return request("/auth/register", {
    method: "POST",
    body: JSON.stringify({ email, full_name, password, role }),
  });
}

export async function getMe(): Promise<User> {
  return request("/auth/me");
}

export async function fetchWorkspaceData(farmId?: number): Promise<{
  farms: Farm[];
  fields: FieldItem[];
  cycles: CropCycle[];
  inputs: InputItem[];
  tasks: WorkerTask[];
  expenses: Expense[];
  harvests: HarvestRecord[];
  performance: FarmPerformance | null;
}> {
  const farms = await request<Farm[]>("/farms");
  const activeId = farmId ?? farms[0]?.id;
  if (!activeId) {
    return { farms, fields: [], cycles: [], inputs: [], tasks: [], expenses: [], harvests: [], performance: null };
  }
  const [fields, cycles, inputs, tasks, expenses, harvests, performance] = await Promise.all([
    request<FieldItem[]>(`/fields?farm_id=${activeId}`),
    request<CropCycle[]>("/crop-cycles"),
    request<InputItem[]>(`/inputs?farm_id=${activeId}`),
    request<WorkerTask[]>("/tasks"),
    request<Expense[]>(`/expenses?farm_id=${activeId}`),
    request<HarvestRecord[]>("/harvests"),
    request<FarmPerformance>(`/farms/${activeId}/performance?refresh=true`),
  ]);
  return { farms, fields, cycles, inputs, tasks, expenses, harvests, performance };
}

export const apiPost = <T>(path: string, payload: unknown): Promise<T> =>
  request(path, { method: "POST", body: JSON.stringify(payload) });

export const apiPatch = <T>(path: string, payload: unknown): Promise<T> =>
  request(path, { method: "PATCH", body: JSON.stringify(payload) });

export const syncBatch = (mutations: OfflineMutation[]) =>
  apiPost<{ applied: number; duplicates_skipped: number; errors: string[] }>("/sync/batch", {
    mutations: mutations.map((m) => ({
      client_mutation_id: m.client_mutation_id,
      entity_type: m.entity_type,
      payload: m.payload,
    })),
  });
