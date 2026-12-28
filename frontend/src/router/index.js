import { createRouter, createWebHistory } from "vue-router";
import { auth } from "../store/auth.js";

import LoginView from "../views/LoginView.vue";
import ClientHome from "../views/client/ClientHome.vue";
import NewColisView from "../views/client/NewColisView.vue";
import ColisDetailView from "../views/client/ColisDetailView.vue";
import ClientHistory from "../views/client/ClientHistory.vue";
import ClientTracking from "../views/client/ClientTracking.vue";
import ClientProfile from "../views/client/ClientProfile.vue";
import RelayHome from "../views/relay/RelayHome.vue";
import RelayHistory from "../views/relay/RelayHistory.vue";
import RelayStats from "../views/relay/RelayStats.vue";
import RelayProfile from "../views/relay/RelayProfile.vue";
import GestionDashboard from "../views/gestion/GestionDashboard.vue";
import GestionRelais from "../views/gestion/GestionRelais.vue";
import GestionColis from "../views/gestion/GestionColis.vue";
import GestionTraitement from "../views/gestion/GestionTraitement.vue";
import CourierHome from "../views/courier/CourierHome.vue";
import CourierHistory from "../views/courier/CourierHistory.vue";
import CourierProfile from "../views/courier/CourierProfile.vue";

// Rôles qui n'ont pas encore un espace dédié : ils atterrissent sur l'espace
// responsable de relais, le plus proche de leurs besoins (lecture globale).
const ROLE_HOME = {
  CLIENT: "client-home",
  RELAY_MANAGER: "relay-home",
  ADMIN: "gestion-dashboard",
  MANAGER: "gestion-dashboard",
  COURIER: "courier-home",
};

const routes = [
  { path: "/login", name: "login", component: LoginView, meta: { public: true } },
  { path: "/", redirect: "/login" },

  { path: "/client", name: "client-home", component: ClientHome, meta: { roles: ["CLIENT"] } },
  { path: "/client/nouveau", name: "client-new", component: NewColisView, meta: { roles: ["CLIENT"] } },
  { path: "/client/colis/:id", name: "client-colis", component: ColisDetailView, meta: { roles: ["CLIENT"] }, props: true },
  { path: "/client/historique", name: "client-history", component: ClientHistory, meta: { roles: ["CLIENT"] } },
  { path: "/client/suivi", name: "client-tracking", component: ClientTracking, meta: { roles: ["CLIENT"] } },
  { path: "/client/profil", name: "client-profile", component: ClientProfile, meta: { roles: ["CLIENT"] } },

  {
    path: "/relais",
    name: "relay-home",
    component: RelayHome,
    meta: { roles: ["RELAY_MANAGER", "ADMIN", "MANAGER", "COURIER"] },
  },
  {
    path: "/relais/historique",
    name: "relay-history",
    component: RelayHistory,
    meta: { roles: ["RELAY_MANAGER", "ADMIN", "MANAGER", "COURIER"] },
  },
  {
    path: "/relais/statistiques",
    name: "relay-stats",
    component: RelayStats,
    meta: { roles: ["RELAY_MANAGER", "ADMIN", "MANAGER", "COURIER"] },
  },
  {
    path: "/relais/profil",
    name: "relay-profile",
    component: RelayProfile,
    meta: { roles: ["RELAY_MANAGER", "ADMIN", "MANAGER", "COURIER"] },
  },

  {
    path: "/gestion",
    name: "gestion-dashboard",
    component: GestionDashboard,
    meta: { roles: ["ADMIN", "MANAGER"] },
  },
  {
    path: "/gestion/relais",
    name: "gestion-relais",
    component: GestionRelais,
    meta: { roles: ["ADMIN", "MANAGER"] },
  },
  {
    path: "/gestion/colis",
    name: "gestion-colis",
    component: GestionColis,
    meta: { roles: ["ADMIN", "MANAGER"] },
  },
  {
    path: "/gestion/traitement",
    name: "gestion-traitement",
    component: GestionTraitement,
    meta: { roles: ["ADMIN", "MANAGER"] },
  },

  {
    path: "/livreur",
    name: "courier-home",
    component: CourierHome,
    meta: { roles: ["COURIER", "ADMIN"] },
  },
  {
    path: "/livreur/historique",
    name: "courier-history",
    component: CourierHistory,
    meta: { roles: ["COURIER", "ADMIN"] },
  },
  {
    path: "/livreur/profil",
    name: "courier-profile",
    component: CourierProfile,
    meta: { roles: ["COURIER", "ADMIN"] },
  },
];

const router = createRouter({ history: createWebHistory(), routes });

router.beforeEach((to) => {
  if (to.meta.public) {
    if (to.name === "login" && auth.isAuthenticated.value) {
      return { name: ROLE_HOME[auth.role.value] || "login" };
    }
    return true;
  }

  if (!auth.isAuthenticated.value) return { name: "login" };

  if (to.meta.roles && !to.meta.roles.includes(auth.role.value)) {
    return { name: ROLE_HOME[auth.role.value] || "login" };
  }

  return true;
});

export default router;
export { ROLE_HOME };
