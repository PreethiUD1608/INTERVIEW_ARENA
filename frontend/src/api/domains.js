import { apiRequest } from "./client";

export function fetchDomains() {
  return apiRequest("/domains");
}
