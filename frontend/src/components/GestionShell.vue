<script setup>
import { useRouter } from "vue-router";
import { AlertTriangle, Box, LayoutDashboard, LogOut, Warehouse } from "@lucide/vue";
import { auth } from "../store/auth.js";

defineProps({
  title: { type: String, default: "" },
  subtitle: { type: String, default: "" },
});

const router = useRouter();

function initials() {
  const u = auth.state.user;
  if (!u) return "?";
  const a = (u.first_name || u.username || "?")[0];
  const b = (u.last_name || "")[0] || "";
  return (a + b).toUpperCase();
}

function logout() {
  auth.logout();
  router.push({ name: "login" });
}
</script>

<template>
  <div class="gestion-shell">
    <aside class="gestion-sidebar">
      <div class="gestion-brand">
        <div class="mark"><Warehouse :size="18" /></div>
        <div>
          <strong>RelaisColis CM</strong>
          <span>Espace gestion</span>
        </div>
      </div>

      <nav class="gestion-nav">
        <RouterLink :to="{ name: 'gestion-dashboard' }"><LayoutDashboard :size="17" /> Vue d'ensemble</RouterLink>
        <RouterLink :to="{ name: 'gestion-relais' }"><Warehouse :size="17" /> Points relais</RouterLink>
        <RouterLink :to="{ name: 'gestion-colis' }"><Box :size="17" /> Colis</RouterLink>
        <RouterLink :to="{ name: 'gestion-traitement' }"><AlertTriangle :size="17" /> Colis à traiter</RouterLink>
      </nav>

      <button class="gestion-footer-user" @click="logout">
        <div class="avatar-lg" style="width: 34px; height: 34px; font-size: 12px; margin-bottom: 0;">{{ initials() }}</div>
        <div class="body">
          <strong>{{ auth.state.user?.first_name || auth.state.user?.username }}</strong>
          <span>{{ auth.state.user?.role_label }}</span>
        </div>
        <LogOut :size="16" />
      </button>
    </aside>

    <div class="gestion-main">
      <header class="gestion-topbar" v-if="title">
        <div>
          <h1>{{ title }}</h1>
          <p v-if="subtitle">{{ subtitle }}</p>
        </div>
        <slot name="topbar-action" />
      </header>

      <main class="gestion-content">
        <slot />
      </main>
    </div>
  </div>
</template>
