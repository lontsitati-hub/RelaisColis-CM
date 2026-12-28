import { computed, reactive } from "vue";
import { api } from "../api.js";

const state = reactive({
  user: JSON.parse(localStorage.getItem("relaiscolis_user") || "null"),
  token: localStorage.getItem("relaiscolis_access") || "",
});

function persist() {
  if (state.token) localStorage.setItem("relaiscolis_access", state.token);
  else localStorage.removeItem("relaiscolis_access");

  if (state.user) localStorage.setItem("relaiscolis_user", JSON.stringify(state.user));
  else localStorage.removeItem("relaiscolis_user");
}

async function login(username, password) {
  const tokens = await api.login(username, password);
  state.token = tokens.access;
  persist();
  state.user = await api.me();
  persist();
  return state.user;
}

function logout() {
  state.user = null;
  state.token = "";
  persist();
}

export const auth = {
  state,
  login,
  logout,
  isAuthenticated: computed(() => Boolean(state.token && state.user)),
  role: computed(() => state.user?.role || null),
};
