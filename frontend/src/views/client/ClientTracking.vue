<script setup>
import { computed, onMounted, ref } from "vue";
import { RouterLink, useRouter } from "vue-router";
import { Box, Clock3, Plus, Search, User } from "@lucide/vue";
import AppShell from "../../components/AppShell.vue";
import { api } from "../../api.js";

const router = useRouter();
const colis = ref([]);
const loading = ref(true);
const error = ref("");

const statusLabel = {
  ENREGISTRE: "En attente de dépôt",
  EN_LIVRAISON: "En livraison",
  DEPOSE: "Prêt à retirer",
};

const enCours = computed(() =>
  colis.value
    .filter((c) => ["ENREGISTRE", "EN_LIVRAISON", "DEPOSE"].includes(c.statut))
    .sort((a, b) => new Date(b.cree_le) - new Date(a.cree_le)),
);

async function load() {
  loading.value = true;
  error.value = "";
  try {
    colis.value = await api.mesColis();
  } catch (err) {
    error.value = "Impossible de charger vos colis.";
  } finally {
    loading.value = false;
  }
}

onMounted(load);
</script>

<template>
  <AppShell greeting="Suivi en cours" name="Vos colis actifs">
    <div v-if="error" class="error-banner" style="margin-bottom: 14px;">{{ error }}</div>
    <div v-if="loading" class="empty-state">Chargement…</div>

    <div v-else-if="!enCours.length" class="empty-state">
      <strong>Rien en cours</strong>
      Tous vos colis ont été retirés, ou vous n'en avez pas encore envoyé.
    </div>

    <div v-else class="colis-list">
      <RouterLink
        v-for="item in enCours"
        :key="item.id"
        :to="{ name: 'client-colis', params: { id: item.id } }"
        class="colis-row"
      >
        <div class="icon"><Box :size="17" /></div>
        <div class="body">
          <strong>{{ item.reference }}</strong>
          <span>{{ statusLabel[item.statut] }}</span>
        </div>
        <span class="pill" :class="`pill-${item.statut}`">{{ item.statut }}</span>
      </RouterLink>
    </div>

    <template #nav>
      <RouterLink :to="{ name: 'client-home' }" class="nav-link"><Box :size="18" /> Accueil</RouterLink>
      <RouterLink :to="{ name: 'client-history' }" class="nav-link"><Clock3 :size="18" /> Historique</RouterLink>
      <div class="nav-fab-slot">
        <button class="nav-fab" @click="router.push({ name: 'client-new' })" aria-label="Nouveau colis"><Plus :size="22" /></button>
      </div>
      <RouterLink :to="{ name: 'client-tracking' }" class="nav-link active"><Search :size="18" /> Suivi</RouterLink>
      <RouterLink :to="{ name: 'client-profile' }" class="nav-link"><User :size="18" /> Profil</RouterLink>
    </template>
  </AppShell>
</template>
