<script setup>
import { onMounted, ref } from "vue";
import { useRoute, useRouter } from "vue-router";
import { ArrowLeft, CheckCircle2, Clock3, Lock, RefreshCw } from "@lucide/vue";
import { api } from "../../api.js";

const props = defineProps({ id: { type: [String, Number], required: true } });
const route = useRoute();
const router = useRouter();

const suivi = ref(null);
const colis = ref(null);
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

function formatDate(date) {
  return new Intl.DateTimeFormat("fr-FR", { day: "2-digit", month: "short", hour: "2-digit", minute: "2-digit" }).format(new Date(date));
}

async function load() {
  loading.value = true;
  error.value = "";
  try {
    const [s, mine] = await Promise.all([api.suiviColis(props.id), api.mesColis()]);
    suivi.value = s;
    colis.value = mine.find((c) => String(c.id) === String(props.id)) || null;
  } catch (err) {
    error.value = "Impossible de charger ce colis.";
  } finally {
    loading.value = false;
  }
}

onMounted(load);
</script>

<template>
  <div class="app-shell">
    <header class="app-topbar">
      <button class="icon-btn" @click="router.push({ name: 'client-home' })"><ArrowLeft :size="18" /></button>
      <div class="greeting" style="text-align: right;"><strong>Suivi du colis</strong></div>
    </header>

    <main class="app-main">
      <div v-if="error" class="error-banner" style="margin-bottom: 14px;">{{ error }}</div>
      <div v-if="loading" class="empty-state">Chargement…</div>

      <template v-else-if="suivi">
        <div class="page-head" style="display: flex; align-items: center; justify-content: space-between;">
          <div>
            <h1>{{ suivi.reference }}</h1>
            <span class="pill" :class="`pill-${suivi.statut}`" style="margin-top: 6px; display: inline-flex;">{{ statusLabel[suivi.statut] || suivi.statut }}</span>
          </div>
          <button class="icon-btn" @click="load"><RefreshCw :size="16" :class="{ spin: loading }" /></button>
        </div>

        <div v-if="colis?.code_retrait" class="code-box" :class="{ inactive: suivi.statut !== 'DEPOSE' }">
          <div>
            <small>{{ suivi.statut === 'DEPOSE' ? 'Code à présenter au point relais' : 'Code de retrait (pas encore actif)' }}</small>
            <div class="value">{{ colis.code_retrait }}</div>
          </div>
          <Lock :size="24" style="opacity: .85;" />
        </div>

        <div class="section-label">Historique</div>
        <div class="card">
          <div class="timeline">
            <div class="timeline-row" v-for="event in [...suivi.historique].reverse()" :key="event.id">
              <div>
                <strong>{{ statusLabel[event.nouveau_statut] || event.nouveau_statut }}</strong>
                <span><Clock3 :size="11" style="vertical-align: -1px;" /> {{ formatDate(event.cree_le) }} · {{ event.operateur_username || "Système" }}</span>
              </div>
            </div>
            <div v-if="!suivi.historique.length" class="timeline-row">
              <div><strong>Colis enregistré</strong><span>En attente de dépôt au point relais</span></div>
            </div>
          </div>
        </div>

        <div v-if="suivi.statut === 'RETIRE'" class="card" style="margin-top: 14px; display: flex; gap: 10px; align-items: center;">
          <CheckCircle2 :size="18" color="var(--green)" />
          <span>Ce colis a été retiré avec succès.</span>
        </div>
      </template>
    </main>
  </div>
</template>
