export interface User {
  user_id: string;
  role: string;
  organisation_id: string;
  display_name: string;
  email: string;
  picture?: string | null;
}

export interface Organisation {
  organisation_id: string;
  name: string;
  type: string;
  latitude: number;
  longitude: number;
  location_name: string;
  verified: boolean;
  created_at: string;
}

export interface InventoryItem {
  inventory_id: string;
  organisation_id: string;
  category: string;
  size: string;
  beneficiary_group: string;
  condition: string;
  total_accepted_quantity: number;
  available_quantity: number;
  reserved_quantity: number;
  dispatched_quantity: number;
  delivered_quantity: number;
  withdrawn_quantity: number;
  centre_name?: string;
  location_name?: string;
  donor_name?: string;
  version: number;
  created_at: string;
  updated_at: string;
}

export interface ReliefRequest {
  request_id: string;
  organisation_id: string;
  original_text?: string;
  requested_items: RequestedItem[];
  requested_kits: any[];
  allocated_quantities: Record<string, any>;
  fulfilled_quantities: Record<string, any>;
  deadline?: string;
  destination?: string;
  notes?: string;
  beneficiary_group: string;
  priority_factors: Record<string, any>;
  priority_score: number;
  status: string;
  version: number;
  created_at: string;
  updated_at: string;
}

export interface RequestedItem {
  category: string;
  quantity: number;
  beneficiary_group: string;
  size?: string;
}

export interface AllocationPlan {
  plan_id: string;
  algorithm: string;
  solver_status: string;
  allocations: AllocationItem[];
  shortages: ShortageItem[];
  objective_metrics: Record<string, any>;
  explanation?: string;
  status: string;
  version: number;
  approved_by?: string;
  created_at: string;
  updated_at: string;
}

export interface AllocationItem {
  inventory_id: string;
  request_id: string;
  category: string;
  quantity: number;
  size?: string;
  beneficiary_group?: string;
}

export interface ShortageItem {
  request_id: string;
  category: string;
  needed: number;
  allocated: number;
  deficit: number;
}

export interface Assignment {
  assignment_id: string;
  plan_id: string;
  request_id: string;
  source_organisation_id: string;
  destination_organisation_id: string;
  volunteer_id?: string;
  items: any[];
  status: string;
  deadline?: string;
  picked_up_at?: string;
  delivered_at?: string;
  confirmed_at?: string;
  version: number;
  created_at: string;
  updated_at: string;
}

export interface WeatherSnapshot {
  location_id: string;
  latitude: number;
  longitude: number;
  forecast: WeatherHour[];
  source: string;
  mode: string;
  risk_indicators: RiskIndicators;
  fetched_at: string;
  expires_at: string;
}

export interface WeatherHour {
  time: string;
  temperature_2m: number;
  apparent_temperature: number;
  snowfall: number;
  precipitation_probability: number;
  wind_speed_10m: number;
  weather_code: number;
}

export interface RiskIndicators {
  overall_risk: string;
  snowfall_risk: string;
  temperature_risk: string;
  wind_risk: string;
  risk_score: number;
  affected_hours: number;
}

export interface Notification {
  notification_id: string;
  recipient_id: string;
  type: string;
  message: string;
  related_entity_id?: string;
  status: string;
  created_at: string;
}

export interface OverviewMetrics {
  total_accepted_donations: number;
  available_resources: number;
  reserved_resources: number;
  dispatched_resources: number;
  delivered_resources: number;
  complete_kits_allocated: number;
  pending_deliveries: number;
  confirmed_deliveries: number;
  demand_fulfilment_pct: number;
  inventory_utilisation_pct: number;
  weather_replanning_events: number;
  remaining_shortages: number;
}

export interface ExtractionResult {
  items: { category?: string; quantity?: number; beneficiary_group?: string; size?: string }[];
  deadline_text?: string;
  deadline_iso?: string;
  destination?: string;
  missing_fields: string[];
  notes?: string;
  status: string;
  original_text: string;
  extraction_mode?: 'ai' | 'fallback' | string;
  provider?: string;
  ai_error?: string;
}
