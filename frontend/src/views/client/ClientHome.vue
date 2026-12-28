<script setup>
import { computed, onMounted, ref } from "vue";
import { RouterLink, useRouter } from "vue-router";
import { Archive, Box, Clock3, Plus, Search, Send, User } from "@lucide/vue";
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
  RETIRE: "Retiré",
  EXPIRE: "Expiré",
  RETOURNE: "Retourné",
};

const enCours = computed(() => colis.value.filter((c) => ["ENREGISTRE", "EN_LIVRAISON", "DEPOSE"].includes(c.statut)));
const retires = computed(() => colis.value.filter((c) => c.statut === "RETIRE"));
const recents = computed(() =>
  [...colis.value].sort((a, b) => new Date(b.cree_le) - new Date(a.cree_le)).slice(0, 3),
);

async function load() {
  loading.value = true;
  error.value = "";
  try {
    colis.value = await api.mesColis();
  } catch (err) {
    error.value = "Impossible de charger vos colis pour le moment.";
  } finally {
    loading.value = false;
  }
}

onMounted(load);
</script>

<template>
  <AppShell greeting="Bonjour 👋" name="Mon espace client">
    <div class="hero-banner">
      <Send :size="76" class="hero-glyph" />
      <h2>Envoyez un colis en toute sécurité</h2>
      <p>Choisissez un point relais et récupérez votre colis avec un code à usage unique.</p>
      <button class="btn btn-primary" @click="router.push({ name: 'client-new' })">
        <Plus :size="16" /> Nouveau colis
      </button>
    </div>

    <div class="quick-actions">
      <button class="quick-action" @click="router.push({ name: 'client-new' })">
        <div class="glyph blue"><Box :size="19" /></div> Envoyer un colis
      </button>
      <button class="quick-action" @click="router.push({ name: 'client-tracking' })">
        <div class="glyph amber"><Search :size="19" /></div> Suivre un colis
      </button>
      <button class="quick-action" @click="router.push({ name: 'client-history' })">
        <div class="glyph green"><Archive :size="19" /></div> Historique
      </button>
    </div>

    <div v-if="error" class="error-banner" style="margin-bottom: 14px;">{{ error }}</div>

    <div class="stat-row">
      <div class="stat-pill"><strong>{{ colis.length }}</strong><span>Colis total</span></div>
      <div class="stat-pill"><strong class="accent">{{ enCours.length }}</strong><span>En cours</span></div>
      <div class="stat-pill"><strong>{{ retires.length }}</strong><span>Retirés</span></div>
    </div>

    <div class="section-title">
      <span>Colis récents</span>
      <RouterLink :to="{ name: 'client-history' }" class="link">Voir tout</RouterLink>
    </div>

    <div v-if="loading" class="empty-state">Chargement…</div>
    <div v-else-if="!recents.length" class="empty-state">
      <strong>Aucun colis pour l'instant</strong>
      Envoyez votre premier colis pour commencer.
    </div>
    <div v-else class="colis-list">
      <RouterLink
        v-for="item in recents"
        :key="item.id"
        :to="{ name: 'client-colis', params: { id: item.id } }"
        class="colis-row"
      >
        <div class="icon"><Box :size="17" /></div>
        <div class="body">
          <strong>{{ item.reference }}</strong>
          <span>{{ statusLabel[item.statut] || item.statut }}</span>
        </div>
        <span class="pill" :class="`pill-${item.statut}`">{{ item.statut }}</span>
      </RouterLink>
    </div>

    <template #nav>
      <RouterLink :to="{ name: 'client-home' }" class="nav-link active"><Box :size="18" /> Accueil</RouterLink>
      <RouterLink :to="{ name: 'client-history' }" class="nav-link"><Clock3 :size="18" /> Historique</RouterLink>
      <div class="nav-fab-slot">
        <button class="nav-fab" @click="router.push({ name: 'client-new' })" aria-label="Nouveau colis"><Plus :size="22" /></button>
      </div>
      <RouterLink :to="{ name: 'client-tracking' }" class="nav-link"><Search :size="18" /> Suivi</RouterLink>
      <RouterLink :to="{ name: 'client-profile' }" class="nav-link"><User :size="18" /> Profil</RouterLink>
    </template>
  </AppShell>
</template>
