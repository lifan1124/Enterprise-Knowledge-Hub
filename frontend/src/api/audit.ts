import { apiRequest } from "./client";
import type { AuditLog } from "../types/api";

export function getAuditLogs(): Promise<AuditLog[]> {
  return apiRequest<AuditLog[]>("/audit-logs/?limit=100");
}
