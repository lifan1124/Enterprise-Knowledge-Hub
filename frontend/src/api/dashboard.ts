import { apiRequest } from "./client";
import type { DashboardSummary } from "../types/api";

export function getDashboardSummary(): Promise<DashboardSummary> {
  return apiRequest<DashboardSummary>("/dashboard/summary");
}
