const API_BASE = (
  import.meta.env.VITE_API_URL || "https://education-consultancy-os.onrender.com"
).replace(/\/$/, "");

export async function apiRequest(path, options = {}) {
  const token = localStorage.getItem("eco_token");
  const isFormData = options.body instanceof FormData;
  const headers = {
    ...(isFormData ? {} : { "Content-Type": "application/json" }),
    ...(token ? { Authorization: `Bearer ${token}` } : {}),
    ...options.headers,
  };

  const res = await fetch(`${API_BASE}${path}`, {
    ...options,
    headers,
  });

  if (res.status === 204) return null;

  const contentType = res.headers.get("content-type") || "";
  if (!res.ok) {
    const data = await res.json().catch(() => null);
    if (res.status === 401) {
      localStorage.removeItem("eco_token");
      localStorage.removeItem("eco_user");
    }
    throw new Error(data?.error?.message || data?.detail || `Request failed (${res.status})`);
  }

  if (!contentType.includes("application/json")) {
    return res.blob();
  }

  return res.json();
}

export const api = {
  health: () => apiRequest("/health"),
  dbHealth: () => apiRequest("/health/db"),
  login: (email, password, role) =>
    apiRequest("/api/v1/auth/login", {
      method: "POST",
      body: JSON.stringify({ email, password, role }),
    }),
  me: () => apiRequest("/api/v1/auth/me"),
  logout: () => {
    localStorage.removeItem("eco_token");
    localStorage.removeItem("eco_user");
  },
  listLeads: () => apiRequest("/api/v1/crm/leads"),
  createLead: (payload) =>
    apiRequest("/api/v1/crm/leads", { method: "POST", body: JSON.stringify(payload) }),
  deleteLead: (id) => apiRequest(`/api/v1/crm/leads/${id}`, { method: "DELETE" }),
  listApplications: () => apiRequest("/api/v1/applications"),
  createApplication: (payload) =>
    apiRequest("/api/v1/applications", { method: "POST", body: JSON.stringify(payload) }),
  updateApplicationStatus: (id, status) =>
    apiRequest(`/api/v1/applications/${id}`, { method: "PATCH", body: JSON.stringify({ status }) }),
  deleteApplication: (id) =>
    apiRequest(`/api/v1/applications/${id}`, { method: "DELETE" }),
  listDocuments: () => apiRequest("/api/v1/documents"),
  createDocument: (payload) =>
    apiRequest("/api/v1/documents", { method: "POST", body: JSON.stringify(payload) }),
  uploadDocument: (id, file) => {
    const form = new FormData();
    form.append("file", file);
    return apiRequest(`/api/v1/documents/${id}/upload`, { method: "POST", body: form });
  },
  downloadDocument: (id) => apiRequest(`/api/v1/documents/${id}/download`),
  updateDocument: (id, payload) =>
    apiRequest(`/api/v1/documents/${id}`, { method: "PATCH", body: JSON.stringify(payload) }),
  deleteDocument: (id) =>
    apiRequest(`/api/v1/documents/${id}`, { method: "DELETE" }),
};
