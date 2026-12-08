import { apiRequest } from "./client";

export function startInterview(payload) {
  return apiRequest("/interviews/start", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function fetchInterviewSession(sessionId) {
  return apiRequest(`/interviews/${sessionId}`);
}

export function submitInterviewAnswer(sessionId, payload) {
  return apiRequest(`/interviews/${sessionId}/submit-answer`, {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function fetchNextQuestion(sessionId) {
  return apiRequest(`/interviews/${sessionId}/next-question`, {
    method: "POST",
  });
}

export function endInterviewSession(sessionId) {
  return apiRequest(`/interviews/${sessionId}/end`, {
    method: "POST",
  });
}

export function fetchInterviewHistory() {
  return apiRequest("/interviews/history");
}
