import { apiRequest } from "./client";

export function registerStudent(payload) {
  return apiRequest("/auth/register", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function loginStudent(payload) {
  return apiRequest("/auth/login", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function fetchStudentProfile() {
  return apiRequest("/students/profile");
}
