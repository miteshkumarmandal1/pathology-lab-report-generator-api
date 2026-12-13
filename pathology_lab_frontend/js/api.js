const API_BASE = "http://127.0.0.1:8000/api/v1";

async function apiRequest(path, options = {}) {
  const config = { ...options, headers: { ...(options.headers || {}) } };
  if (config.body && typeof config.body !== "string") {
    config.headers["Content-Type"] = "application/json";
    config.body = JSON.stringify(config.body);
  }
  let response;
  try {
    response = await fetch(`${API_BASE}${path}`, config);
  } catch (error) {
    throw new Error("Cannot connect to the backend. Start FastAPI at http://127.0.0.1:8000.");
  }
  if (!response.ok) {
    let message = `Request failed (${response.status})`;
    try {
      const data = await response.json();
      message = typeof data.detail === "string" ? data.detail : JSON.stringify(data.detail || data);
    } catch (_) {}
    throw new Error(message);
  }
  if (response.status === 204) return null;
  const type = response.headers.get("content-type") || "";
  return type.includes("application/json") ? response.json() : response;
}
const api = {
  health: () => apiRequest("/health"),
  templates: () => apiRequest("/templates"),
  template: id => apiRequest(`/templates/${encodeURIComponent(id)}`),
  createTemplate: data => apiRequest("/templates", { method: "POST", body: data }),
  updateTemplate: (id, data) => apiRequest(`/templates/${encodeURIComponent(id)}`, { method: "PUT", body: data }),
  deleteTemplate: id => apiRequest(`/templates/${encodeURIComponent(id)}`, { method: "DELETE" }),
  reports: () => apiRequest("/reports"),
  report: id => apiRequest(`/reports/${encodeURIComponent(id)}`),
  createReport: data => apiRequest("/reports", { method: "POST", body: data }),
  settings: () => apiRequest("/settings"),
  updateSettings: data => apiRequest("/settings", { method: "PUT", body: data }),
  pdfUrl: id => `${API_BASE}/reports/${encodeURIComponent(id)}/pdf`
};