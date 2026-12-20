import { openDB } from "idb";

export interface OfflineMutation {
  client_mutation_id: string;
  entity_type: "task_status" | "expense" | "harvest";
  payload: Record<string, unknown>;
  queued_at: string;
}

const DB_NAME = "farmos_offline_db";
const STORE_NAME = "mutations";

async function getDb() {
  return openDB(DB_NAME, 1, {
    upgrade(db) {
      if (!db.objectStoreNames.contains(STORE_NAME)) {
        db.createObjectStore(STORE_NAME, { keyPath: "client_mutation_id" });
      }
    },
  });
}

export async function enqueueMutation(
  entity_type: OfflineMutation["entity_type"],
  payload: Record<string, unknown>
): Promise<OfflineMutation> {
  const item: OfflineMutation = {
    client_mutation_id: `mob-${Date.now()}-${Math.random().toString(36).slice(2, 8)}`,
    entity_type,
    payload,
    queued_at: new Date().toISOString(),
  };
  const db = await getDb();
  await db.put(STORE_NAME, item);
  return item;
}

export async function getPendingMutations(): Promise<OfflineMutation[]> {
  try {
    const db = await getDb();
    return await db.getAll(STORE_NAME);
  } catch {
    return [];
  }
}

export async function clearMutations(ids: string[]): Promise<void> {
  const db = await getDb();
  const tx = db.transaction(STORE_NAME, "readwrite");
  for (const id of ids) {
    await tx.store.delete(id);
  }
  await tx.done;
}
