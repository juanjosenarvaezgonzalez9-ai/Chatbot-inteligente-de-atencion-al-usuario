/**
 * Cliente HTTP base para comunicarse con la API de HelpDesk AI.
 */

const API_BASE_URL = "/api";

async function apiRequest(endpoint, options = {}) {
  const headers = {
    "Content-Type": "application/json",
    ...(options.headers || {}),
  };

  const token = localStorage.getItem("helpdesk_token");
  if (token) {
    headers.Authorization = `Bearer ${token}`;
  }

  const response = await fetch(`${API_BASE_URL}${endpoint}`, {
    ...options,
    headers,
  });

  const data = await response.json().catch(() => null);

  if (!response.ok) {
    const errorMessage = data?.message || "No se pudo completar la solicitud.";
    throw new Error(errorMessage);
  }

  return data;
}
