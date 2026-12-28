<script setup>
import { computed, onMounted, ref } from "vue";
import { RouterLink } from "vue-router";
import { BarChart3, Box, Clock3, RefreshCw, User } from "@lucide/vue";
import AppShell from "../../components/AppShell.vue";
import { api } from "../../api.js";

const PAGE_SIZE = 8;

const colis = ref([]);
const loading = ref(true);
const error = ref("");
const query = ref("");
const filter = ref("TOUS");
const visibleCount = ref(PAGE_SIZE);

const FILTERS = [
  { key: "TOUS", label: "Tous" },
  { key: "ENREGISTRE", label: "À déposer" },
  { key: "EN_LIVRAISON", label: "En livraison" },
  { key: "DEPOSE", label: "À retirer" },
  { key: "RETIRE", label: "Retirés" },
  { key: "EXPIRE", label: "Expirés" },
  { key: "RETOURNE", label: "Retournés" },
];

const statusLabel = {
  ENREGISTRE: "En attente de dépôt",
  EN_LIVRAISON: "En livraison",
  DEPOSE: "Prêt à retirer",
  RETIRE: "Retiré",
  EXPIRE: "Expiré",
  RETOURNE: "Retourné",
};

const filtered = computed(() =>
  [...colis.value]
    .filter((c) => filter.value === "TOUS" || c.statut === filter.value)
    .filter((c) => !query.value || c.reference.toLowerCase().includes(query.value.toLowerCase()))
    .sort((a, b) => new Date(b.cree_le) - new Date(a.cree_le)),
);

const visible = computed(() => filtered.value.slice(0, visibleCount.value));

function loadMore() {
  visibleCount.value += PAGE_SIZE;
}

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

onMounted(load);
</script>

<template>
  <AppShell greeting="Colis du relais" name="Historique">
    <div class="field" style="margin-bottom: 14px;">
      <input v-model="query" placeholder="Rechercher une référence…" />
    </div>

    <div style="display: flex; gap: 8px; overflow-x: auto; padding-bottom: 4px; margin-bottom: 16px;">
      <button
        v-for="f in FILTERS"
        :key="f.key"
        class="btn btn-sm"
        :class="filter === f.key ? 'btn-primary' : 'btn-secondary'"
        style="flex-shrink: 0;"
        @click="filter = f.key"
      >{{ f.label }}</button>
    </div>

    <div v-if="error" class="error-banner" style="margin-bottom: 14px;">{{ error }}</div>
    <div v-if="loading" class="empty-state">Chargement…</div>
    <div v-else-if="!filtered.length" class="empty-state">
      <strong>Aucun colis</strong>
      Aucun résultat pour ce filtre.
    </div>

    <div v-else class="colis-list">
      <div v-for="item in visible" :key="item.id" class="colis-row">
        <div class="icon"><Box :size="17" /></div>
        <div class="body">
          <strong>{{ item.reference }}</strong>
          <span>Client #{{ item.client }} · {{ statusLabel[item.statut] || item.statut }}</span>
        </div>
        <span class="pill" :class="`pill-${item.statut}`">{{ item.statut }}</span>
      </div>

      <button v-if="visibleCount < filtered.length" class="btn btn-secondary btn-block" @click="loadMore">
        Charger plus ({{ filtered.length - visibleCount }} restants)
      </button>
    </div>

    <template #nav>
      <RouterLink :to="{ name: 'relay-home' }" class="nav-link"><Box :size="18" /> Accueil</RouterLink>
      <RouterLink :to="{ name: 'relay-history' }" class="nav-link active"><Clock3 :size="18" /> Historique</RouterLink>
      <div class="nav-fab-slot">
        <button class="nav-fab" @click="load" aria-label="Actualiser"><RefreshCw :size="22" :class="{ spin: loading }" /></button>
      </div>
      <RouterLink :to="{ name: 'relay-stats' }" class="nav-link"><BarChart3 :size="18" /> Stats</RouterLink>
      <RouterLink :to="{ name: 'relay-profile' }" class="nav-link"><User :size="18" /> Profil</RouterLink>
    </template>
  </AppShell>
</template>
