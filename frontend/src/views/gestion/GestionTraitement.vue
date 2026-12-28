<script setup>
import { computed, onMounted, ref } from "vue";
import { AlertTriangle, RefreshCw, RotateCcw } from "@lucide/vue";
import GestionShell from "../../components/GestionShell.vue";
import { api, ApiError } from "../../api.js";

const colis = ref([]);
const loading = ref(true);
const error = ref("");
const busyId = ref(null);
const traiting = ref(false);
const feedback = ref("");

const enRetardDeDepot = computed(() =>
  colis.value.filter((c) => c.statut === "DEPOSE" && c.date_limite_retrait && new Date(c.date_limite_retrait) < new Date()),
);
const expires = computed(() => colis.value.filter((c) => c.statut === "EXPIRE"));

async function load() {
  loading.value = true;
  error.value = "";
  try {
    colis.value = await api.mesColis();
  } catch (err) {
    error.value = "Impossible de charger les colis.";
  } finally {
    loading.value = false;
  }
}

async function traiterExpires() {
  traiting.value = true;
  error.value = "";
  feedback.value = "";
  try {
    const resultat = await api.traiterExpires();
    feedback.value = resultat.traites > 0
      ? `${resultat.traites} colis marqué(s) comme expiré(s).`
      : "Aucun colis en retard à traiter pour le moment.";
    await load();
  } catch (err) {
    error.value = err instanceof ApiError ? err.message : "Échec du traitement.";
  } finally {
    traiting.value = false;
  }
}

async function confirmerRetour(item) {
  busyId.value = item.id;
  error.value = "";
  try {
    await api.retournerColis(item.id);
    await load();
  } catch (err) {
    error.value = err instanceof ApiError ? err.message : "Échec du retour.";
  } finally {
    busyId.value = null;
  }
}

onMounted(load);
</script>

<template>
  <GestionShell title="Colis à traiter" subtitle="Colis en retard de retrait et retours à confirmer">
    <template #topbar-action>
      <button class="icon-btn" @click="load"><RefreshCw :size="16" :class="{ spin: loading }" /></button>
    </template>

    <div v-if="error" class="error-banner" style="margin-bottom: 16px;">{{ error }}</div>
    <div v-if="feedback" class="card" style="margin-bottom: 16px; color: var(--green); font-weight: 600;">{{ feedback }}</div>
    <div v-if="loading" class="empty-state">Chargement…</div>

    <template v-else>
      <div class="section-title">
        <span>En retard de retrait ({{ enRetardDeDepot.length }})</span>
        <button class="btn btn-primary btn-sm" :disabled="traiting || !enRetardDeDepot.length" @click="traiterExpires">
          <AlertTriangle :size="14" /> {{ traiting ? "Traitement…" : "Traiter les colis expirés" }}
        </button>
      </div>
      <p style="color: var(--muted); font-size: 12.5px; margin: -8px 0 14px;">
        Colis déposés dont la date limite de retrait est dépassée. Le bouton les marque "Expiré",
        conformément à la règle métier officielle.
      </p>
      <div v-if="!enRetardDeDepot.length" class="empty-state" style="padding: 20px;">Rien en retard pour le moment.</div>
      <div v-else class="table-wrap" style="margin-bottom: 26px;">
        <table class="data-table">
          <thead><tr><th>Référence</th><th>Client</th><th>Relais</th><th>Date limite dépassée depuis</th></tr></thead>
          <tbody>
            <tr v-for="item in enRetardDeDepot" :key="item.id">
              <td><strong>{{ item.reference }}</strong></td>
              <td>#{{ item.client }}</td>
              <td>#{{ item.relais }}</td>
              <td>{{ new Date(item.date_limite_retrait).toLocaleDateString("fr-FR") }}</td>
            </tr>
          </tbody>
        </table>
      </div>

      <div class="section-title"><span>Expirés, en attente de retour ({{ expires.length }})</span></div>
      <div v-if="!expires.length" class="empty-state" style="padding: 20px;">Aucun colis expiré en attente.</div>
      <div v-else class="table-wrap">
        <table class="data-table">
          <thead><tr><th>Référence</th><th>Client</th><th>Relais</th><th></th></tr></thead>
          <tbody>
            <tr v-for="item in expires" :key="item.id">
              <td><strong>{{ item.reference }}</strong></td>
              <td>#{{ item.client }}</td>
              <td>#{{ item.relais }}</td>
              <td class="row-actions">
                <button class="btn btn-secondary btn-sm" :disabled="busyId === item.id" @click="confirmerRetour(item)">
                  <RotateCcw :size="14" /> Confirmer le retour
                </button>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </template>
  </GestionShell>
</template>
