<script setup>
import { computed, onMounted, reactive, ref } from "vue";
import { Plus, X } from "@lucide/vue";
import GestionShell from "../../components/GestionShell.vue";
import ReceiptModal from "../../components/ReceiptModal.vue";
import { api, ApiError } from "../../api.js";
import { auth } from "../../store/auth.js";

const PAGE_SIZE = 10;

const colis = ref([]);
const relaisList = ref([]);
const loading = ref(true);
const error = ref("");
const query = ref("");
const filter = ref("TOUS");
const visibleCount = ref(PAGE_SIZE);

const showModal = ref(false);
const saving = ref(false);
const formError = ref("");
const form = reactive({ relais: "", client: "" });

const openCodeFor = ref(null);
const codeInput = ref("");
const busyId = ref(null);
const rowError = ref({});
const receipt = ref(null);

const isAdmin = computed(() => auth.role.value === "ADMIN");

function operateurNom() {
  const u = auth.state.user;
  return u ? `${u.first_name || u.username} ${u.last_name || ""}`.trim() : "";
}

const FILTERS = [
  { key: "TOUS", label: "Tous" },
  { key: "ENREGISTRE", label: "En attente de dépôt" },
  { key: "EN_LIVRAISON", label: "En livraison" },
  { key: "DEPOSE", label: "Prêt à retirer" },
  { key: "RETIRE", label: "Retiré" },
  { key: "EXPIRE", label: "Expiré" },
  { key: "RETOURNE", label: "Retourné" },
];

const relaisParId = computed(() => Object.fromEntries(relaisList.value.map((r) => [r.id, r.nom])));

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
    const [c, r] = await Promise.all([api.mesColis(), api.relais()]);
    colis.value = c;
    relaisList.value = r;
  } catch (err) {
    error.value = "Impossible de charger les colis.";
  } finally {
    loading.value = false;
  }
}

function openCreate() {
  form.relais = "";
  form.client = "";
  formError.value = "";
  showModal.value = true;
}

function closeModal() {
  showModal.value = false;
}

async function submit() {
  saving.value = true;
  formError.value = "";
  try {
    await api.creerColis(Number(form.relais), Number(form.client));
    showModal.value = false;
    await load();
  } catch (err) {
    formError.value = err instanceof ApiError ? err.message : "Échec de la création.";
  } finally {
    saving.value = false;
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
  <GestionShell title="Colis" subtitle="Tous les colis enregistrés sur le réseau">
    <div class="toolbar">
      <div class="filters">
        <div class="field"><input v-model="query" placeholder="Rechercher une référence…" /></div>
        <button
          v-for="f in FILTERS" :key="f.key" class="btn btn-sm"
          :class="filter === f.key ? 'btn-primary' : 'btn-secondary'"
          @click="filter = f.key"
        >{{ f.label }}</button>
      </div>
      <button class="btn btn-primary" @click="openCreate"><Plus :size="16" /> Nouveau colis</button>
    </div>

    <div v-if="error" class="error-banner" style="margin-bottom: 16px;">{{ error }}</div>
    <div v-if="loading" class="empty-state">Chargement…</div>

    <div v-else class="table-wrap">
      <table class="data-table">
        <thead>
          <tr>
            <th>Référence</th><th>Client</th><th>Relais</th><th>Statut</th><th>Créé le</th>
            <th v-if="isAdmin"></th>
          </tr>
        </thead>
        <tbody>
          <template v-for="item in visible" :key="item.id">
            <tr>
              <td><strong>{{ item.reference }}</strong></td>
              <td>#{{ item.client }}</td>
              <td>{{ relaisParId[item.relais] || `#${item.relais}` }}</td>
              <td><span class="pill" :class="`pill-${item.statut}`">{{ item.statut }}</span></td>
              <td>{{ new Date(item.cree_le).toLocaleDateString("fr-FR") }}</td>
              <td v-if="isAdmin" class="row-actions">
                <button v-if="['ENREGISTRE', 'EN_LIVRAISON'].includes(item.statut)" class="btn btn-primary btn-sm" :disabled="busyId === item.id" @click="confirmerDepot(item)">Déposer</button>
                <button v-else-if="item.statut === 'DEPOSE'" class="btn btn-secondary btn-sm" @click="toggleCode(item)">
                  {{ openCodeFor === item.id ? "Annuler" : "Saisir le code" }}
                </button>
              </td>
            </tr>
            <tr v-if="isAdmin && openCodeFor === item.id">
              <td :colspan="6">
                <div class="code-input-row" style="max-width: 320px;">
                  <input v-model="codeInput" placeholder="Code de retrait" @keyup.enter="confirmerRetrait(item)" />
                  <button class="btn btn-primary btn-sm" :disabled="busyId === item.id || !codeInput" @click="confirmerRetrait(item)">Valider</button>
                </div>
                <div v-if="rowError[item.id]" class="error-banner" style="margin-top: 8px; max-width: 320px;">{{ rowError[item.id] }}</div>
              </td>
            </tr>
          </template>
          <tr v-if="!filtered.length"><td :colspan="isAdmin ? 6 : 5" style="color: var(--muted);">Aucun colis pour ce filtre.</td></tr>
        </tbody>
      </table>
    </div>

    <div v-if="visibleCount < filtered.length" style="text-align: center; margin-top: 16px;">
      <button class="btn btn-secondary btn-sm" @click="loadMore">Charger plus ({{ filtered.length - visibleCount }} restants)</button>
    </div>

    <div v-if="showModal" class="modal-overlay" @click.self="closeModal">
      <div class="modal-card">
        <div class="modal-head">
          <h2 style="font-size: 17px;">Nouveau colis</h2>
          <button class="icon-btn" @click="closeModal"><X :size="16" /></button>
        </div>

        <div v-if="formError" class="error-banner" style="margin-bottom: 14px;">{{ formError }}</div>

        <form @submit.prevent="submit">
          <div class="field">
            <label>Point relais</label>
            <select v-model="form.relais" required>
              <option value="" disabled>Choisir un relais</option>
              <option v-for="r in relaisList" :key="r.id" :value="r.id">{{ r.nom }} — {{ r.quartier }}</option>
            </select>
          </div>
          <div class="field">
            <label>ID du client</label>
            <input v-model="form.client" type="number" placeholder="Ex. : 5" required />
          </div>

          <div class="action-row" style="justify-content: flex-end;">
            <button type="button" class="btn btn-secondary" @click="closeModal">Annuler</button>
            <button type="submit" class="btn btn-primary" :disabled="saving || !form.relais || !form.client">
              {{ saving ? "Création…" : "Créer le colis" }}
            </button>
          </div>
        </form>
      </div>
    </div>
  </GestionShell>

  <ReceiptModal v-if="receipt" v-bind="receipt" @close="receipt = null" />
</template>
