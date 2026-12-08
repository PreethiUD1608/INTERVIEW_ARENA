const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || "/api";
export const TOKEN_STORAGE_KEY = "interview_arena_token";

function extractErrorMessage(data, status) {
  if (!data || !data.detail) {
    return `Request failed with status ${status}`;
  }
  if (typeof data.detail === "string") {
    return data.detail;
  }
  if (Array.isArray(data.detail) && data.detail.length > 0) {
    return data.detail
      .map((item) => item?.msg || JSON.stringify(item))
      .join(" ");
  }
  return `Request failed with status ${status}`;
}

export async function apiRequest(path, options = {}) {
  const token = localStorage.getItem(TOKEN_STORAGE_KEY);
  const headers = {
    "Content-Type": "application/json",
    ...(token ? { Authorization: `Bearer ${token}` } : {}),
    ...(options.headers || {}),
  };

  const response = await fetch(`${API_BASE_URL}${path}`, {
    ...options,
    headers,
  });

  const data = await response.json().catch(() => ({}));
  if (!response.ok) {
    throw new Error(extractErrorMessage(data, response.status));
  }
  return data;
}

export function fetchHealth() {
  return apiRequest("/health");
}
