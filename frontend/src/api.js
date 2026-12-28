const API_BASE = import.meta.env.VITE_API_BASE_URL || "/api";

class ApiError extends Error {
  constructor(message, status) {
    super(message);
    this.status = status;
  }
}

function getToken() {
  return localStorage.getItem("relaiscolis_access") || "";
}

async function request(path, { method = "GET", body, auth = true } = {}) {
  const headers = { "Content-Type": "application/json" };
  if (auth) {
    const token = getToken();
    if (token) headers.Authorization = `Bearer ${token}`;
  }

  const response = await fetch(`${API_BASE}${path}`, {
    method,
    headers,
    body: body ? JSON.stringify(body) : undefined,
  });

  const isJson = response.headers.get("content-type")?.includes("application/json");
  const payload = isJson ? await response.json() : null;

  if (!response.ok) {
    const message =
      payload?.detail ||
      payload?.code ||
      (payload && typeof payload === "object" ? Object.values(payload).flat().join(" ") : null) ||
      `Erreur ${response.status}`;
    throw new ApiError(message, response.status);
  }

  return payload?.data !== undefined ? payload.data : payload;
}

export const api = {
  login: (username, password) =>
    request("/auth/token/", { method: "POST", body: { username, password }, auth: false }),
  me: () => request("/auth/me/"),

  relaisDisponibles: () => request("/relais/?disponible=true"),
  relais: () => request("/relais/"),
  creerRelais: (payload) => request("/relais/", { method: "POST", body: payload }),
  modifierRelais: (id, payload) => request(`/relais/${id}/`, { method: "PATCH", body: payload }),

  mesColis: () => request("/colis/"),
  creerColis: (relaisId, clientId) =>
    request("/colis/", { method: "POST", body: clientId ? { relais: relaisId, client: clientId } : { relais: relaisId } }),
  suiviColis: (id) => request(`/colis/${id}/suivi/`),

  confirmerLivraison: (id) => request(`/colis/${id}/confirmer-livraison/`, { method: "POST" }),
  deposerColis: (id) => request(`/colis/${id}/deposer/`, { method: "POST" }),
  retirerColis: (id, code) => request(`/colis/${id}/retirer/`, { method: "POST", body: { code } }),
  traiterExpires: () => request("/traiter-expires/", { method: "POST" }),
  retournerColis: (id) => request(`/colis/${id}/retourner/`, { method: "POST" }),

  statistiques: () => request("/statistiques/"),
};

export { ApiError };
