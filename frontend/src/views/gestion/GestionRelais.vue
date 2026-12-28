<script setup>
import { computed, onMounted, reactive, ref } from "vue";
import { Pencil, Plus, X } from "@lucide/vue";
import GestionShell from "../../components/GestionShell.vue";
import { api, ApiError } from "../../api.js";

const relaisList = ref([]);
const loading = ref(true);
const error = ref("");
const query = ref("");

const showModal = ref(false);
const editing = ref(null);
const saving = ref(false);
const formError = ref("");

const EMPTY_FORM = {
  nom: "", adresse: "", quartier: "", ville: "Douala", repere: "",
  horaires: "", telephone: "", capacite: 10, responsable: "", actif: true,
};
const form = reactive({ ...EMPTY_FORM });

const filtered = computed(() =>
  relaisList.value.filter(
    (r) => !query.value || r.nom.toLowerCase().includes(query.value.toLowerCase()) || r.quartier.toLowerCase().includes(query.value.toLowerCase()),
  ),
);

async function load() {
  loading.value = true;
  error.value = "";
  try {
    relaisList.value = await api.relais();
  } catch (err) {
    error.value = "Impossible de charger les points relais.";
  } finally {
    loading.value = false;
  }
}

function openCreate() {
  editing.value = null;
  Object.assign(form, EMPTY_FORM);
  formError.value = "";
  showModal.value = true;
}

function openEdit(relais) {
  editing.value = relais;
  Object.assign(form, {
    nom: relais.nom, adresse: relais.adresse, quartier: relais.quartier, ville: relais.ville,
    repere: relais.repere || "", horaires: relais.horaires, telephone: relais.telephone || "",
    capacite: relais.capacite, responsable: relais.responsable || "", actif: relais.actif,
  });
  formError.value = "";
  showModal.value = true;
}

function closeModal() {
  showModal.value = false;
}

async function submit() {
  saving.value = true;
  formError.value = "";
  const payload = {
    nom: form.nom, adresse: form.adresse, quartier: form.quartier, ville: form.ville,
    repere: form.repere, horaires: form.horaires, telephone: form.telephone,
    capacite: Number(form.capacite), actif: form.actif,
    responsable: form.responsable ? Number(form.responsable) : null,
  };
  try {
    if (editing.value) await api.modifierRelais(editing.value.id, payload);
    else await api.creerRelais(payload);
    showModal.value = false;
    await load();
  } catch (err) {
    formError.value = err instanceof ApiError ? err.message : "Échec de l'enregistrement.";
  } finally {
    saving.value = false;
  }
}

onMounted(load);
</script>

<template>
  <GestionShell title="Points relais" subtitle="Créez et gérez les points relais du réseau">
    <div class="toolbar">
      <div class="filters">
        <div class="field"><input v-model="query" placeholder="Rechercher un nom ou un quartier…" /></div>
      </div>
      <button class="btn btn-primary" @click="openCreate"><Plus :size="16" /> Nouveau relais</button>
    </div>

    <div v-if="error" class="error-banner" style="margin-bottom: 16px;">{{ error }}</div>
    <div v-if="loading" class="empty-state">Chargement…</div>

    <div v-else class="table-wrap">
      <table class="data-table">
        <thead>
          <tr>
            <th>Nom</th><th>Quartier</th><th>Capacité</th><th>Occupation</th>
            <th>Disponible</th><th>Actif</th><th>Responsable</th><th></th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="r in filtered" :key="r.id">
            <td><strong>{{ r.nom }}</strong></td>
            <td>{{ r.quartier }}</td>
            <td>{{ r.capacite }}</td>
            <td>{{ r.occupation }} / {{ r.capacite }}</td>
            <td><span class="pill" :class="r.est_disponible ? 'pill-RETIRE' : 'pill-EXPIRE'">{{ r.est_disponible ? "Oui" : "Non" }}</span></td>
            <td><span class="pill" :class="r.actif ? 'pill-RETIRE' : 'pill-RETOURNE'">{{ r.actif ? "Actif" : "Inactif" }}</span></td>
            <td>{{ r.responsable ? `#${r.responsable}` : "—" }}</td>
            <td class="row-actions">
              <button class="btn btn-secondary btn-sm" @click="openEdit(r)"><Pencil :size="14" /> Modifier</button>
            </td>
          </tr>
          <tr v-if="!filtered.length"><td colspan="8" style="color: var(--muted);">Aucun point relais.</td></tr>
        </tbody>
      </table>
    </div>

    <div v-if="showModal" class="modal-overlay" @click.self="closeModal">
      <div class="modal-card">
        <div class="modal-head">
          <h2 style="font-size: 17px;">{{ editing ? "Modifier le point relais" : "Nouveau point relais" }}</h2>
          <button class="icon-btn" @click="closeModal"><X :size="16" /></button>
        </div>

        <div v-if="formError" class="error-banner" style="margin-bottom: 14px;">{{ formError }}</div>

        <form @submit.prevent="submit">
          <div class="form-grid">
            <div class="field field-full"><label>Nom</label><input v-model="form.nom" required /></div>
            <div class="field field-full"><label>Adresse</label><input v-model="form.adresse" required /></div>
            <div class="field"><label>Quartier</label><input v-model="form.quartier" required /></div>
            <div class="field"><label>Ville</label><input v-model="form.ville" required /></div>
            <div class="field field-full"><label>Repère</label><input v-model="form.repere" placeholder="Ex. : face à la pharmacie" /></div>
            <div class="field"><label>Horaires</label><input v-model="form.horaires" placeholder="Ex. : Lun-Sam 8h-19h" required /></div>
            <div class="field"><label>Téléphone</label><input v-model="form.telephone" /></div>
            <div class="field"><label>Capacité</label><input v-model="form.capacite" type="number" min="1" required /></div>
            <div class="field"><label>ID responsable (optionnel)</label><input v-model="form.responsable" type="number" placeholder="Ex. : 7" /></div>
          </div>

          <div class="field">
            <label style="display: flex; align-items: center; gap: 8px;">
              <input type="checkbox" v-model="form.actif" style="width: auto; height: auto;" /> Relais actif
            </label>
          </div>

          <div class="action-row" style="justify-content: flex-end;">
            <button type="button" class="btn btn-secondary" @click="closeModal">Annuler</button>
            <button type="submit" class="btn btn-primary" :disabled="saving">{{ saving ? "Enregistrement…" : "Enregistrer" }}</button>
          </div>
        </form>
      </div>
    </div>
  </GestionShell>
</template>
