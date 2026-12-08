import { apiRequest } from "./client";

export function fetchDashboard() {
  return apiRequest("/performance/dashboard");
}

export function fetchPerformanceReport(sessionId) {
  return apiRequest(`/performance/report/${sessionId}`);
}
