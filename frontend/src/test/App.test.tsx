import { fireEvent, render, screen } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";
import { AuthPanel } from "../components/AuthPanel";
import { CropCalendarPanel } from "../components/CropCalendarPanel";
import { FieldMapPanel } from "../components/FieldMapPanel";
import { FinanceHarvestPanel } from "../components/FinanceHarvestPanel";
import { InventoryTasksPanel } from "../components/InventoryTasksPanel";
import type { CropCycle, FieldItem } from "../types/farm";

const SAMPLE_FIELD: FieldItem = {
  id: 1,
  farm_id: 1,
  name: "North Block",
  soil_type: "Clay Loam",
  area_ha: 24.5,
  centroid_lat: 38.547,
  centroid_lng: -121.742,
  boundary_geojson: {
    type: "Polygon",
    coordinates: [
      [
        [-121.745, 38.545],
        [-121.74, 38.545],
        [-121.74, 38.549],
        [-121.745, 38.549],
        [-121.745, 38.545],
      ],
    ],
  },
};

const SAMPLE_CYCLE: CropCycle = {
  id: 1,
  field_id: 1,
  crop_name: "Hard Red Wheat",
  variety: "Patwin 515",
  season: "2026-Spring",
  planting_date: "2026-02-10",
  expected_harvest_date: "2026-06-28",
  actual_harvest_date: null,
  stage: "flowering",
  target_yield_kg: 95000,
  status: "active",
};

describe("FarmOS UI Components", () => {
  it("renders AuthPanel and fills demo credentials", () => {
    render(<AuthPanel onAuthenticated={vi.fn()} />);
    expect(screen.getByRole("heading", { name: /FarmOS Operations/i })).toBeInTheDocument();
    fireEvent.click(screen.getByRole("button", { name: /Fill Seed Demo/i }));
    expect((screen.getByLabelText(/Email/i) as HTMLInputElement).value).toBe("manager@farmos.org");
  });

  it("renders FieldMapPanel polygons and area summary", () => {
    render(<FieldMapPanel farmId={1} fields={[SAMPLE_FIELD]} onRefresh={vi.fn()} />);
    expect(screen.getByRole("img", { name: /Interactive field boundary map/i })).toBeInTheDocument();
    expect(screen.getByText(/24.5 ha/i)).toBeInTheDocument();
  });

  it("renders CropCalendarPanel and InventoryTasksPanel", () => {
    render(<CropCalendarPanel fields={[SAMPLE_FIELD]} cycles={[SAMPLE_CYCLE]} onRefresh={vi.fn()} />);
    expect(screen.getByText(/Hard Red Wheat/i)).toBeInTheDocument();

    render(
      <InventoryTasksPanel
        farmId={1}
        fields={[SAMPLE_FIELD]}
        cycles={[SAMPLE_CYCLE]}
        inputs={[{ id: 1, farm_id: 1, name: "Urea", category: "fertilizer", unit: "kg", quantity_on_hand: 5, reorder_threshold: 20, unit_cost: 0.7 }]}
        tasks={[{ id: 1, field_id: 1, crop_cycle_id: 1, title: "Top-dress", task_type: "fertilizing", status: "pending", due_date: "2026-05-18", estimated_hours: 4, actual_hours: 0, hourly_rate: 22, notes: "" }]}
        offlineMode={true}
        onRefresh={vi.fn()}
      />
    );
    expect(screen.getByText("Low")).toBeInTheDocument();
    expect(screen.getByRole("button", { name: /Queue Done/i })).toBeInTheDocument();
  });

  it("renders FinanceHarvestPanel profitability table", () => {
    render(
      <FinanceHarvestPanel
        farmId={1}
        fields={[SAMPLE_FIELD]}
        cycles={[SAMPLE_CYCLE]}
        expenses={[]}
        harvests={[]}
        performance={{
          farm_id: 1,
          total_area_ha: 24.5,
          field_count: 1,
          active_cycles: 1,
          total_expenses: 500,
          total_harvest_kg: 10000,
          total_revenue: 4500,
          gross_margin: 4000,
          cost_per_ha: 20.4,
          yield_per_ha: 408.16,
          low_stock_count: 0,
          expense_breakdown: { input: 500 },
          field_performance: [{ field_id: 1, field_name: "North Block", area_ha: 24.5, expenses: 500, revenue: 4500, harvest_kg: 10000, margin: 4000 }],
        }}
        offlineMode={false}
        onRefresh={vi.fn()}
      />
    );
    expect(screen.getByText(/\$4000\.00/)).toBeInTheDocument();
  });
});
