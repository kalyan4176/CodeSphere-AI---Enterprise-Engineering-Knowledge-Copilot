const API_BASE = "http://localhost:8000/api/v1";

export async function apiRequest(endpoint, options = {}) {
  const token = localStorage.getItem("access_token");

  // Determine headers
  const headers = {
    ...(options.headers || {})
  };

  if (token) {
    headers["Authorization"] = `Bearer ${token}`;
  }

  if (!options.useFormBody && !headers["Content-Type"]) {
    headers["Content-Type"] = "application/json";
  }

  // Handle request body formatting
  let body = options.body;
  if (options.body && typeof options.body === "object" && !options.useFormBody) {
    body = JSON.stringify(options.body);
  }

  const response = await fetch(`${API_BASE}${endpoint}`, {
    ...options,
    headers,
    body
  });

  if (response.status === 401) {
    localStorage.removeItem("access_token");
    localStorage.removeItem("user");
    if (
      !window.location.pathname.startsWith("/login") &&
      !window.location.pathname.startsWith("/register")
    ) {
      window.location.href = "/login";
    }
    throw new Error("Session expired. Please log in again.");
  }

  if (!response.ok) {
    const errorData = await response.json().catch(() => ({}));
    throw new Error(errorData.detail || "An unexpected error occurred.");
  }

  if (response.status === 204) {
    return {};
  }

  return response.json();
}
