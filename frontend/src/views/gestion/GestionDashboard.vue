<script setup>
import { onMounted, ref } from "vue";
import { RouterLink } from "vue-router";
import { Package } from "@lucide/vue";
import GestionShell from "../../components/GestionShell.vue";
import { api } from "../../api.js";

const stats = ref(null);
const recents = ref([]);
const loading = ref(true);
const error = ref("");

const statusLabel = {
  ENREGISTRE: "En attente de dépôt",
  EN_LIVRAISON: "En livraison",
  DEPOSE: "Prêt à retirer",
  RETIRE: "Retiré",
  EXPIRE: "Expiré",
  RETOURNE: "Retourné",
};

async function load() {
  loading.value = true;
  error.value = "";
  try {
    const [s, colis] = await Promise.all([api.statistiques(), api.mesColis()]);
    stats.value = s;
    recents.value = [...colis].sort((a, b) => new Date(b.cree_le) - new Date(a.cree_le)).slice(0, 6);
  } catch (err) {
    error.value = "Impossible de charger le tableau de bord.";
  } finally {
    loading.value = false;
  }
}

onMounted(load);
</script>

<template>
  <GestionShell title="Vue d'ensemble" subtitle="Activité globale du réseau de relais">
    <div v-if="error" class="error-banner" style="margin-bottom: 16px;">{{ error }}</div>
    <div v-if="loading" class="empty-state">Chargement…</div>

    <template v-else-if="stats">
      <div class="dash-grid">
        <div class="dash-stat"><span class="label">Colis au total</span><strong>{{ stats.colis_total }}</strong></div>
        <div class="dash-stat"><span class="label">Colis retirés</span><strong>{{ stats.colis_retires }}</strong></div>
        <div class="dash-stat"><span class="label">Points relais</span><strong>{{ stats.relais_total }}</strong></div>
        <div class="dash-stat"><span class="label">Places libres</span><strong>{{ stats.places_disponibles }}</strong></div>
      </div>

      <div style="display: grid; grid-template-columns: 1.3fr 1fr; gap: 20px; align-items: start;">
        <div>
          <div class="section-title">
            <span>Colis récents</span>
            <RouterLink :to="{ name: 'gestion-colis' }" class="link">Voir tout</RouterLink>
          </div>
          <div class="table-wrap">
            <table class="data-table">
              <thead>
                <tr><th>Référence</th><th>Client</th><th>Statut</th><th>Créé le</th></tr>
              </thead>
              <tbody>
                <tr v-for="item in recents" :key="item.id">
                  <td>{{ item.reference }}</td>
                  <td>#{{ item.client }}</td>
                  <td><span class="pill" :class="`pill-${item.statut}`">{{ item.statut }}</span></td>
                  <td>{{ new Date(item.cree_le).toLocaleDateString("fr-FR") }}</td>
                </tr>
                <tr v-if="!recents.length"><td colspan="4" style="color: var(--muted);">Aucun colis pour le moment.</td></tr>
              </tbody>
            </table>
          </div>
        </div>

        <div>
          <div class="section-title"><span>Répartition par statut</span></div>
          <div class="card">
            <div class="menu-list">
              <div class="menu-item" v-for="(count, statut) in stats.colis_par_statut" :key="statut">
                <div class="glyph"><Package :size="16" /></div>
                <div class="body"><strong>{{ statusLabel[statut] || statut }}</strong><span>{{ count }} colis</span></div>
              </div>
            </div>
          </div>

          <div class="section-label">Capacité du réseau</div>
          <div class="card">
            <div style="display: flex; justify-content: space-between; margin-bottom: 8px; font-size: 13px;">
              <span>{{ stats.occupation_totale }} / {{ stats.capacite_totale }} places occupées</span>
            </div>
            <div style="height: 8px; border-radius: 999px; background: var(--surface-2); overflow: hidden;">
              <div
                style="height: 100%; border-radius: 999px; background: var(--blue);"
                :style="{ width: `${stats.capacite_totale ? Math.min(100, (stats.occupation_totale / stats.capacite_totale) * 100) : 0}%` }"
              ></div>
            </div>
          </div>
        </div>
      </div>
    </template>
  </GestionShell>
</template>
