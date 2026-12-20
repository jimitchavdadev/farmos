export interface User {
  id: number;
  email: string;
  full_name: string;
  role: string;
}

export interface Farm {
  id: number;
  name: string;
  region: string;
  total_area_ha: number;
}

export interface GeoPolygon {
  type: "Polygon";
  coordinates: number[][][];
}

export interface FieldItem {
  id: number;
  farm_id: number;
  name: string;
  soil_type: string;
  area_ha: number;
  centroid_lat: number;
  centroid_lng: number;
  boundary_geojson: GeoPolygon;
}

export interface CropCycle {
  id: number;
  field_id: number;
  crop_name: string;
  variety: string;
  season: string;
  planting_date: string;
  expected_harvest_date: string;
  actual_harvest_date: string | null;
  stage: string;
  target_yield_kg: number;
  status: string;
}

export interface InputItem {
  id: number;
  farm_id: number;
  name: string;
  category: string;
  unit: string;
  quantity_on_hand: number;
  reorder_threshold: number;
  unit_cost: number;
}

export interface WorkerTask {
  id: number;
  field_id: number;
  crop_cycle_id: number | null;
  title: string;
  task_type: string;
  status: string;
  due_date: string;
  estimated_hours: number;
  actual_hours: number;
  hourly_rate: number;
  notes: string;
}

export interface Expense {
  id: number;
  farm_id: number;
  field_id: number | null;
  category: string;
  description: string;
  amount: number;
  incurred_at: string;
  source_ref: string;
}

export interface HarvestRecord {
  id: number;
  crop_cycle_id: number;
  field_id: number;
  quantity_kg: number;
  quality_grade: string;
  moisture_pct: number;
  unit_price: number;
  storage_lot: string;
  harvested_at: string;
}

export interface FarmPerformance {
  farm_id: number;
  total_area_ha: number;
  field_count: number;
  active_cycles: number;
  total_expenses: number;
  total_harvest_kg: number;
  total_revenue: number;
  gross_margin: number;
  cost_per_ha: number;
  yield_per_ha: number;
  low_stock_count: number;
  expense_breakdown: Record<string, number>;
  field_performance: Array<{
    field_id: number;
    field_name: string;
    area_ha: number;
    expenses: number;
    revenue: number;
    harvest_kg: number;
    margin: number;
  }>;
}
