<script setup>
import { computed, onMounted, ref } from "vue";
import { RouterLink } from "vue-router";
import { Box, Clock3, RefreshCw, Truck, User } from "@lucide/vue";
import AppShell from "../../components/AppShell.vue";
import { api, ApiError } from "../../api.js";

const colis = ref([]);
const loading = ref(true);
const error = ref("");
const busyId = ref(null);
const rowError = ref({});

const aLivrer = computed(() => colis.value.filter((c) => c.statut === "ENREGISTRE"));
const enLivraison = computed(() => colis.value.filter((c) => c.statut === "EN_LIVRAISON"));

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

async function confirmer(item) {
  busyId.value = item.id;
  rowError.value = { ...rowError.value, [item.id]: "" };
  try {
    await api.confirmerLivraison(item.id);
    await load();
  } catch (err) {
    rowError.value = { ...rowError.value, [item.id]: err instanceof ApiError ? err.message : "Échec de la confirmation." };
  } finally {
    busyId.value = null;
  }
}

onMounted(load);
</script>

<template>
  <AppShell greeting="Bonjour 👋" name="Mes livraisons">
    <div class="hero-banner">
      <Truck :size="76" class="hero-glyph" />
      <h2>{{ aLivrer.length }} colis à livrer</h2>
      <p>Confirmez l'arrivée d'un colis au point relais dès que vous l'y déposez physiquement.</p>
    </div>

    <div v-if="error" class="error-banner" style="margin-bottom: 14px;">{{ error }}</div>
    <div v-if="loading" class="empty-state">Chargement…</div>

    <template v-else>
      <div class="section-title">À livrer ({{ aLivrer.length }})</div>
      <div v-if="!aLivrer.length" class="empty-state" style="padding: 20px;">Rien à livrer pour le moment.</div>
      <div class="colis-list" v-else>
        <div class="colis-row" v-for="item in aLivrer" :key="item.id" style="align-items: flex-start;">
          <div class="icon"><Box :size="18" /></div>
          <div class="body">
            <strong>{{ item.reference }}</strong>
            <span>Relais #{{ item.relais }}</span>
            <div v-if="rowError[item.id]" class="error-banner" style="margin-top: 8px;">{{ rowError[item.id] }}</div>
          </div>
          <button class="btn btn-primary btn-sm" :disabled="busyId === item.id" @click="confirmer(item)">
            <Truck :size="14" /> Confirmer
          </button>
        </div>
      </div>

      <template v-if="enLivraison.length">
        <div class="section-title">En livraison ({{ enLivraison.length }})</div>
        <div class="colis-list">
          <div class="colis-row" v-for="item in enLivraison" :key="item.id">
            <div class="icon"><Box :size="18" /></div>
            <div class="body"><strong>{{ item.reference }}</strong><span>Relais #{{ item.relais }}</span></div>
            <span class="pill pill-EN_LIVRAISON">En livraison</span>
          </div>
        </div>
      </template>
    </template>

    <template #nav>
      <RouterLink :to="{ name: 'courier-home' }" class="nav-link active"><Box :size="18" /> Accueil</RouterLink>
      <RouterLink :to="{ name: 'courier-history' }" class="nav-link"><Clock3 :size="18" /> Historique</RouterLink>
      <div class="nav-fab-slot">
        <button class="nav-fab" @click="load" aria-label="Actualiser"><RefreshCw :size="22" :class="{ spin: loading }" /></button>
      </div>
      <RouterLink :to="{ name: 'courier-profile' }" class="nav-link"><User :size="18" /> Profil</RouterLink>
    </template>
  </AppShell>
</template>
