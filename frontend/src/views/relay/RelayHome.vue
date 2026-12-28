<script setup>
import { computed, onMounted, ref } from "vue";
import { RouterLink, useRouter } from "vue-router";
import { BarChart3, Box, CheckCircle2, Clock3, KeyRound, PackageCheck, RefreshCw, User, Warehouse } from "@lucide/vue";
import AppShell from "../../components/AppShell.vue";
import ReceiptModal from "../../components/ReceiptModal.vue";
import { api, ApiError } from "../../api.js";
import { auth } from "../../store/auth.js";

const router = useRouter();
const colis = ref([]);
const relaisList = ref([]);
const loading = ref(true);
const error = ref("");
const busyId = ref(null);
const openCodeFor = ref(null);
const codeInput = ref("");
const rowError = ref({});
const receipt = ref(null);

function operateurNom() {
  const u = auth.state.user;
  return u ? `${u.first_name || u.username} ${u.last_name || ""}`.trim() : "";
}

const monRelais = computed(() => relaisList.value.find((r) => r.responsable === auth.state.user?.id) || null);

const enAttenteDepot = computed(() => colis.value.filter((c) => ["ENREGISTRE", "EN_LIVRAISON"].includes(c.statut)));
const enAttenteRetrait = computed(() => colis.value.filter((c) => c.statut === "DEPOSE"));
const termines = computed(() => colis.value.filter((c) => ["RETIRE", "EXPIRE", "RETOURNE"].includes(c.statut)));

async function load() {
  loading.value = true;
  error.value = "";
  try {
    const [mesColis, relais] = await Promise.all([api.mesColis(), api.relais()]);
    colis.value = mesColis;
    relaisList.value = relais;
  } catch (err) {
    error.value = "Impossible de charger les colis de votre relais.";
  } finally {
    loading.value = false;
  }
}

async function confirmerDepot(item) {
  busyId.value = item.id;
  rowError.value = { ...rowError.value, [item.id]: "" };
  try {
    const depot = await api.deposerColis(item.id);
    receipt.value = { type: "depot", reference: item.reference, date: depot.date_depot, operateur: operateurNom() };
    await load();
  } catch (err) {
    rowError.value = { ...rowError.value, [item.id]: err instanceof ApiError ? err.message : "Échec du dépôt." };
  } finally {
    busyId.value = null;
  }
}

function toggleCode(item) {
  openCodeFor.value = openCodeFor.value === item.id ? null : item.id;
  codeInput.value = "";
}

async function confirmerRetrait(item) {
  busyId.value = item.id;
  rowError.value = { ...rowError.value, [item.id]: "" };
  try {
    const retrait = await api.retirerColis(item.id, codeInput.value.trim());
    receipt.value = { type: "retrait", reference: item.reference, date: retrait.date_retrait, operateur: operateurNom() };
    openCodeFor.value = null;
    codeInput.value = "";
    await load();
  } catch (err) {
    rowError.value = { ...rowError.value, [item.id]: err instanceof ApiError ? err.message : "Code invalide." };
  } finally {
    busyId.value = null;
  }
}

onMounted(load);
</script>

<template>
  <AppShell greeting="Bonjour 👋" :name="monRelais?.nom || 'Mon relais'">
    <div class="hero-banner">
      <Warehouse :size="76" class="hero-glyph" />
      <h2 v-if="monRelais">{{ monRelais.occupation }}/{{ monRelais.capacite }} places occupées</h2>
      <h2 v-else>Gérez votre point relais</h2>
      <p>Confirmez les dépôts et validez les retraits avec le code du client.</p>
      <button class="btn btn-primary" @click="router.push({ name: 'relay-stats' })">
        <BarChart3 :size="16" /> Voir les statistiques
      </button>
    </div>

    <div class="quick-actions">
      <div class="quick-action">
        <div class="glyph blue"><Box :size="19" /></div> {{ enAttenteDepot.length }} à déposer
      </div>
      <div class="quick-action">
        <div class="glyph amber"><KeyRound :size="19" /></div> {{ enAttenteRetrait.length }} à retirer
      </div>
      <RouterLink class="quick-action" :to="{ name: 'relay-history' }">
        <div class="glyph green"><Clock3 :size="19" /></div> Historique
      </RouterLink>
    </div>

    <div v-if="error" class="error-banner" style="margin-bottom: 14px;">{{ error }}</div>
    <div v-if="loading" class="empty-state">Chargement…</div>

    <template v-else>
      <div class="section-title">À déposer ({{ enAttenteDepot.length }})</div>
      <div v-if="!enAttenteDepot.length" class="empty-state" style="padding: 20px;">Rien en attente.</div>
      <div class="colis-list" v-else>
        <div class="colis-row" v-for="item in enAttenteDepot" :key="item.id" style="align-items: flex-start;">
          <div class="icon"><Box :size="18" /></div>
          <div class="body">
            <strong>{{ item.reference }}</strong>
            <span>Client #{{ item.client }}</span>
            <span v-if="item.statut === 'EN_LIVRAISON'" class="pill pill-EN_LIVRAISON" style="margin-top: 4px;">En livraison</span>
            <div v-if="rowError[item.id]" class="error-banner" style="margin-top: 8px;">{{ rowError[item.id] }}</div>
          </div>
          <button class="btn btn-primary btn-sm" :disabled="busyId === item.id" @click="confirmerDepot(item)">
            <PackageCheck :size="14" /> Déposer
          </button>
        </div>
      </div>

      <div class="section-title">À retirer ({{ enAttenteRetrait.length }})</div>
      <div v-if="!enAttenteRetrait.length" class="empty-state" style="padding: 20px;">Rien en attente.</div>
      <div class="colis-list" v-else>
        <div class="card" v-for="item in enAttenteRetrait" :key="item.id">
          <div style="display: flex; align-items: center; gap: 12px;">
            <div class="icon"><KeyRound :size="18" /></div>
            <div class="body" style="flex: 1;">
              <strong>{{ item.reference }}</strong>
              <span>Client #{{ item.client }}</span>
            </div>
            <button class="btn btn-secondary btn-sm" @click="toggleCode(item)">
              {{ openCodeFor === item.id ? "Annuler" : "Saisir le code" }}
            </button>
          </div>

          <div v-if="openCodeFor === item.id" style="margin-top: 12px;">
            <div class="code-input-row">
              <input v-model="codeInput" placeholder="Code de retrait" @keyup.enter="confirmerRetrait(item)" />
              <button class="btn btn-primary btn-sm" :disabled="busyId === item.id || !codeInput" @click="confirmerRetrait(item)">
                <CheckCircle2 :size="14" /> Valider
              </button>
            </div>
            <div v-if="rowError[item.id]" class="error-banner" style="margin-top: 8px;">{{ rowError[item.id] }}</div>
          </div>
        </div>
      </div>

      <template v-if="termines.length">
        <div class="section-title">
          <span>Terminés ({{ termines.length }})</span>
          <RouterLink :to="{ name: 'relay-history' }" class="link">Voir tout</RouterLink>
        </div>
        <div class="colis-list">
          <div class="colis-row" v-for="item in termines.slice(0, 3)" :key="item.id">
            <div class="icon"><Box :size="18" /></div>
            <div class="body"><strong>{{ item.reference }}</strong><span>Client #{{ item.client }}</span></div>
            <span class="pill" :class="`pill-${item.statut}`">{{ item.statut }}</span>
          </div>
        </div>
      </template>
    </template>

    <template #nav>
      <RouterLink :to="{ name: 'relay-home' }" class="nav-link active"><Box :size="18" /> Accueil</RouterLink>
      <RouterLink :to="{ name: 'relay-history' }" class="nav-link"><Clock3 :size="18" /> Historique</RouterLink>
      <div class="nav-fab-slot">
        <button class="nav-fab" @click="load" aria-label="Actualiser"><RefreshCw :size="22" :class="{ spin: loading }" /></button>
      </div>
      <RouterLink :to="{ name: 'relay-stats' }" class="nav-link"><BarChart3 :size="18" /> Stats</RouterLink>
      <RouterLink :to="{ name: 'relay-profile' }" class="nav-link"><User :size="18" /> Profil</RouterLink>
    </template>
  </AppShell>

  <ReceiptModal v-if="receipt" v-bind="receipt" @close="receipt = null" />
</template>
