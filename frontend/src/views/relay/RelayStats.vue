<script setup>
import { onMounted, ref } from "vue";
import { RouterLink } from "vue-router";
import { BarChart3, Box, Clock3, RefreshCw, User } from "@lucide/vue";
import AppShell from "../../components/AppShell.vue";
import { api } from "../../api.js";

const stats = ref(null);
const loading = ref(true);
const error = ref("");

const statusLabel = {
  ENREGISTRE: "En attente de dépôt",
  DEPOSE: "Prêt à retirer",
  RETIRE: "Retiré",
  EXPIRE: "Expiré",
  RETOURNE: "Retourné",
};

async function load() {
  loading.value = true;
  error.value = "";
  try {
    stats.value = await api.statistiques();
  } catch (err) {
    error.value = "Impossible de charger les statistiques.";
  } finally {
    loading.value = false;
  }
}

onMounted(load);
</script>

<template>
  <AppShell greeting="Vue d'ensemble" name="Statistiques">
    <div v-if="error" class="error-banner" style="margin-bottom: 14px;">{{ error }}</div>
    <div v-if="loading" class="empty-state">Chargement…</div>

    <template v-else-if="stats">
      <div class="stat-row">
        <div class="stat-pill"><strong>{{ stats.colis_total }}</strong><span>Colis total</span></div>
        <div class="stat-pill"><strong class="accent">{{ stats.colis_retires }}</strong><span>Retirés</span></div>
        <div class="stat-pill"><strong>{{ stats.places_disponibles }}</strong><span>Places libres</span></div>
      </div>

      <div class="section-label">Capacité du relais</div>
      <div class="card" style="margin-bottom: 18px;">
        <div style="display: flex; justify-content: space-between; margin-bottom: 8px; font-size: 13px;">
          <span>{{ stats.occupation_totale }} / {{ stats.capacite_totale }} places occupées</span>
          <span style="color: var(--muted);">{{ stats.relais_total }} relais</span>
        </div>
        <div style="height: 8px; border-radius: 999px; background: var(--surface-2); overflow: hidden;">
          <div
            style="height: 100%; border-radius: 999px; background: var(--blue);"
            :style="{ width: `${stats.capacite_totale ? Math.min(100, (stats.occupation_totale / stats.capacite_totale) * 100) : 0}%` }"
          ></div>
        </div>
      </div>

      <div class="section-label">Colis par statut</div>
      <div class="colis-list">
        <div class="colis-row" v-for="(count, statut) in stats.colis_par_statut" :key="statut">
          <div class="icon"><Box :size="17" /></div>
          <div class="body">
            <strong>{{ statusLabel[statut] || statut }}</strong>
            <span>{{ count }} colis</span>
          </div>
          <span class="pill" :class="`pill-${statut}`">{{ count }}</span>
        </div>
      </div>
    </template>

    <template #nav>
      <RouterLink :to="{ name: 'relay-home' }" class="nav-link"><Box :size="18" /> Accueil</RouterLink>
      <RouterLink :to="{ name: 'relay-history' }" class="nav-link"><Clock3 :size="18" /> Historique</RouterLink>
      <div class="nav-fab-slot">
        <button class="nav-fab" @click="load" aria-label="Actualiser"><RefreshCw :size="22" :class="{ spin: loading }" /></button>
      </div>
      <RouterLink :to="{ name: 'relay-stats' }" class="nav-link active"><BarChart3 :size="18" /> Stats</RouterLink>
      <RouterLink :to="{ name: 'relay-profile' }" class="nav-link"><User :size="18" /> Profil</RouterLink>
    </template>
  </AppShell>
</template>
