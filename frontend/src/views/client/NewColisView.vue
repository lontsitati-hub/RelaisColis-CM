<script setup>
import { onMounted, ref } from "vue";
import { useRouter } from "vue-router";
import { ArrowLeft, CheckCircle2, MapPin } from "@lucide/vue";
import { api } from "../../api.js";

const router = useRouter();
const relaisList = ref([]);
const selected = ref(null);
const loading = ref(true);
const creating = ref(false);
const error = ref("");

async function load() {
  loading.value = true;
  try {
    relaisList.value = await api.relaisDisponibles();
  } catch (err) {
    error.value = "Impossible de charger la liste des points relais.";
  } finally {
    loading.value = false;
  }
}

async function confirm() {
  if (!selected.value) return;
  creating.value = true;
  error.value = "";
  try {
    const colis = await api.creerColis(selected.value);
    router.replace({ name: "client-colis", params: { id: colis.id }, query: { nouveau: "1" } });
  } catch (err) {
    error.value = "Impossible de créer le colis. Réessayez.";
  } finally {
    creating.value = false;
  }
}

onMounted(load);
</script>

<template>
  <div class="app-shell">
    <header class="app-topbar">
      <button class="icon-btn" @click="router.back()"><ArrowLeft :size="18" /></button>
      <div class="greeting" style="text-align: right;"><strong>Nouveau colis</strong></div>
    </header>

    <main class="app-main">
      <div class="page-head">
        <h1>Choisir un point relais</h1>
        <p>Votre colis y sera déposé puis gardé en attente de retrait.</p>
      </div>

      <div v-if="error" class="error-banner" style="margin-bottom: 14px;">{{ error }}</div>
      <div v-if="loading" class="empty-state">Chargement des points relais…</div>
      <div v-else-if="!relaisList.length" class="empty-state">
        <strong>Aucun relais disponible</strong>
        Tous les relais sont actuellement complets ou inactifs.
      </div>

      <div v-else class="relay-pick">
        <button
          v-for="r in relaisList"
          :key="r.id"
          class="relay-option"
          :class="{ selected: selected === r.id }"
          @click="selected = r.id"
        >
          <div>
            <strong><MapPin :size="13" style="vertical-align: -2px;" /> {{ r.nom }}</strong>
            <span>{{ r.quartier }} · {{ r.adresse }}</span>
          </div>
          <span class="capacity">{{ r.places_disponibles }} places</span>
        </button>
      </div>

      <button
        class="btn btn-primary btn-block"
        style="margin-top: 20px;"
        :disabled="!selected || creating"
        @click="confirm"
      >
        <CheckCircle2 :size="16" /> {{ creating ? "Création…" : "Enregistrer mon colis" }}
      </button>
    </main>
  </div>
</template>
