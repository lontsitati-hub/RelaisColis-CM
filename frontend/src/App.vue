<script setup>
import { computed, onMounted, ref } from "vue";
import {
  Activity,
  Archive,
  ArrowUpRight,
  BarChart3,
  Bell,
  Box,
  CheckCircle2,
  ChevronRight,
  CircleAlert,
  Clock3,
  LayoutDashboard,
  MapPin,
  PackageCheck,
  RefreshCw,
  Search,
  Settings2,
  Truck,
  UserRound,
  Warehouse,
  Zap,
} from "@lucide/vue";

const apiBase = import.meta.env.VITE_API_BASE_URL || "/api";
const token = ref(localStorage.getItem("relaiscolis_token") || import.meta.env.VITE_API_TOKEN || "");
const packageId = ref("1");
const loading = ref(false);
const apiState = ref("demo");
const apiMessage = ref("Aperçu local — renseignez un token JWT pour charger les données réelles.");
const activeView = ref("dashboard");
const showNotifications = ref(false);
const showProfileMenu = ref(false);

const sampleStats = {
  colis_total: 12,
  colis_par_statut: { ENREGISTRE: 3, DEPOSE: 4, RETIRE: 3, EXPIRE: 1, RETOURNE: 1 },
  colis_retires: 3,
  relais_total: 4,
  capacite_totale: 70,
  occupation_totale: 38,
  places_disponibles: 32,
};

const sampleTracking = {
  reference: "RC-7F3A91C2",
  statut: "DEPOSE",
  historique: [
    { id: 3, ancien_statut: "ENREGISTRE", nouveau_statut: "DEPOSE", operateur_username: "responsable_demo", cree_le: "2026-12-14T08:42:00Z" },
    { id: 2, ancien_statut: "", nouveau_statut: "ENREGISTRE", operateur_username: "client_demo", cree_le: "2026-12-13T15:18:00Z" },
  ],
};

const samplePackages = [
  { id: 1, reference: "RC-7F3A91C2", statut: "DEPOSE", relais: "Akwa Centre", client: "Client Demo" },
  { id: 2, reference: "RC-29B4E107", statut: "ENREGISTRE", relais: "Bonapriso", client: "Aline M." },
  { id: 3, reference: "RC-83C2D941", statut: "RETIRE", relais: "Bonamoussadi", client: "Marc T." },
  { id: 4, reference: "RC-1A6F4E20", statut: "EXPIRE", relais: "Akwa Centre", client: "Nora K." },
];
const sampleRelays = [
  { id: 1, nom: "Akwa Centre", quartier: "Akwa", capacite: 20, occupation: 14, actif: true },
  { id: 2, nom: "Bonapriso", quartier: "Bonapriso", capacite: 15, occupation: 9, actif: true },
  { id: 3, nom: "Bonamoussadi", quartier: "Bonamoussadi", capacite: 25, occupation: 11, actif: true },
  { id: 4, nom: "Akwa Nord", quartier: "Akwa", capacite: 10, occupation: 4, actif: false },
];

const stats = ref({ ...sampleStats });
const tracking = ref({ ...sampleTracking });
const packages = ref([...samplePackages]);
const relays = ref([...sampleRelays]);

const statusMeta = {
  ENREGISTRE: { label: "Enregistrés", tone: "blue", icon: Archive },
  DEPOSE: { label: "Déposés", tone: "amber", icon: PackageCheck },
  RETIRE: { label: "Retirés", tone: "green", icon: CheckCircle2 },
  EXPIRE: { label: "Expirés", tone: "red", icon: CircleAlert },
  RETOURNE: { label: "Retournés", tone: "slate", icon: RefreshCw },
};

const statusRows = computed(() =>
  Object.entries(stats.value.colis_par_statut || {}).map(([key, value]) => ({
    key,
    value,
    ...statusMeta[key],
    width: stats.value.colis_total ? Math.max(5, Math.round((value / stats.value.colis_total) * 100)) : 0,
  })),
);

const occupationPercent = computed(() => {
  if (!stats.value.capacite_totale) return 0;
  return Math.round((stats.value.occupation_totale / stats.value.capacite_totale) * 100);
});

const timeline = computed(() => [...(tracking.value.historique || [])].sort((a, b) => new Date(a.cree_le) - new Date(b.cree_le)));

const statusLabel = (status) => statusMeta[status]?.label || status;
const formatDate = (date) => new Intl.DateTimeFormat("fr-FR", { day: "2-digit", month: "short", hour: "2-digit", minute: "2-digit" }).format(new Date(date));
const authHeaders = () => token.value ? { Authorization: `Bearer ${token.value}` } : {};

const notifications = computed(() => [
  { tone: "amber", title: `${stats.value.colis_par_statut?.EXPIRE || 0} colis expiré(s)`, text: "À traiter par le réseau" },
  { tone: "blue", title: `${stats.value.places_disponibles || 0} places disponibles`, text: "Capacité mobilisable" },
]);

async function saveToken() {
  localStorage.setItem("relaiscolis_token", token.value);
  apiMessage.value = token.value ? "Token enregistré localement." : "Mode aperçu local activé.";
  apiState.value = token.value ? "ready" : "demo";
  await refreshAll();
}

function logout() {
  token.value = "";
  localStorage.removeItem("relaiscolis_token");
  stats.value = { ...sampleStats };
  tracking.value = { ...sampleTracking };
  packages.value = [...samplePackages];
  relays.value = [...sampleRelays];
  apiState.value = "demo";
  apiMessage.value = "Session terminée — aperçu local activé.";
  showProfileMenu.value = false;
  activeView.value = "dashboard";
}

async function loadStats() {
  if (!token.value) {
    apiState.value = "demo";
    apiMessage.value = "Aperçu local — renseignez un token JWT pour charger les données réelles.";
    return;
  }
  loading.value = true;
  try {
    const response = await fetch(`${apiBase}/statistiques/`, { headers: authHeaders() });
    if (!response.ok) throw new Error(`HTTP ${response.status}`);
    stats.value = (await response.json()).data;
    apiState.value = "online";
    apiMessage.value = "Données synchronisées avec l’API RelaisColis CM.";
  } catch (error) {
    apiState.value = "error";
    apiMessage.value = `API indisponible (${error.message}). Les dernières données affichées sont conservées.`;
  } finally {
    loading.value = false;
  }
}

async function loadTracking() {
  if (!packageId.value) return;
  if (!token.value) {
    tracking.value = { ...sampleTracking, reference: packageId.value === "1" ? sampleTracking.reference : `RC-DEMO-${packageId.value}` };
    return;
  }
  loading.value = true;
  try {
    const response = await fetch(`${apiBase}/colis/${packageId.value}/suivi/`, { headers: authHeaders() });
    if (!response.ok) throw new Error(`HTTP ${response.status}`);
    tracking.value = (await response.json()).data;
    apiState.value = "online";
  } catch (error) {
    apiState.value = "error";
    apiMessage.value = `Suivi indisponible (${error.message}).`;
  } finally {
    loading.value = false;
  }
}

async function loadPackages() {
  if (!token.value) return;
  try {
    const response = await fetch(`${apiBase}/colis/`, { headers: authHeaders() });
    if (!response.ok) throw new Error(`HTTP ${response.status}`);
    const body = await response.json();
    packages.value = body.data || body.results || body;
  } catch (error) {
    apiState.value = "error";
    apiMessage.value = `Liste des colis indisponible (${error.message}).`;
  }
}

async function loadRelays() {
  if (!token.value) return;
  try {
    const response = await fetch(`${apiBase}/relais/`, { headers: authHeaders() });
    if (!response.ok) throw new Error(`HTTP ${response.status}`);
    const body = await response.json();
    relays.value = body.data || body.results || body;
  } catch (error) {
    apiState.value = "error";
    apiMessage.value = `Liste des relais indisponible (${error.message}).`;
  }
}

async function refreshAll() {
  await Promise.all([loadStats(), loadTracking(), loadPackages(), loadRelays()]);
}

onMounted(refreshAll);
</script>

<template>
  <div class="app-shell">
    <aside class="sidebar">
      <div class="brand">
        <div class="brand-mark"><Box :size="19" stroke-width="2.2" /></div>
        <div><strong>RelaisColis</strong><span>CM / OPERATIONS</span></div>
      </div>

      <div class="workspace-label">ESPACE OPÉRATIONS</div>
      <nav class="nav-list" aria-label="Navigation principale">
        <button class="nav-item" :class="{ active: activeView === 'dashboard' }" @click="activeView = 'dashboard'"><LayoutDashboard :size="18" /> Tableau de bord</button>
        <button class="nav-item" :class="{ active: activeView === 'colis' }" @click="activeView = 'colis'"><Archive :size="18" /> Colis <span class="nav-count">{{ stats.colis_total }}</span></button>
        <button class="nav-item" :class="{ active: activeView === 'relais' }" @click="activeView = 'relais'"><MapPin :size="18" /> Points relais</button>
        <button class="nav-item" :class="{ active: activeView === 'analyses' }" @click="activeView = 'analyses'"><BarChart3 :size="18" /> Analyses</button>
      </nav>

      <div class="sidebar-bottom">
        <div class="system-card">
          <div class="system-card-top"><span class="status-dot"></span><span>API opérationnelle</span></div>
          <small>{{ apiState === "online" ? "Synchronisation active" : "Mode aperçu local" }}</small>
        </div>
        <button class="nav-item" :class="{ active: activeView === 'settings' }" @click="activeView = 'settings'; showProfileMenu = false"><Settings2 :size="18" /> Paramètres</button>
        <button class="user-chip" @click="showProfileMenu = !showProfileMenu; showNotifications = false"><div class="avatar">R</div><div><strong>Ryan</strong><span>Administrateur</span></div><ChevronRight :size="16" /></button>
      </div>
    </aside>

    <main class="main-content">
      <header class="topbar">
        <div class="breadcrumb"><span>Opérations</span><ChevronRight :size="14" /><strong>Tableau de bord</strong></div>
        <div class="topbar-actions"><div class="popover-anchor"><button class="icon-button" aria-label="Notifications" @click="showNotifications = !showNotifications; showProfileMenu = false"><Bell :size="18" /><i></i></button><div v-if="showNotifications" class="popover notification-popover"><strong>Notifications</strong><div v-for="notification in notifications" :key="notification.title" class="notification-item"><span class="notification-dot" :class="notification.tone"></span><div><b>{{ notification.title }}</b><small>{{ notification.text }}</small></div></div></div></div><div class="popover-anchor"><button class="profile-button" @click="showProfileMenu = !showProfileMenu; showNotifications = false"><UserRound :size="17" /> Ryan <ChevronRight :size="14" /></button><div v-if="showProfileMenu" class="popover profile-popover"><strong>Ryan</strong><small>Administrateur</small><button @click="activeView = 'settings'; showProfileMenu = false">Ouvrir les paramètres</button><button @click="logout">Se déconnecter</button></div></div></div>
      </header>

      <div class="content-wrap">
        <template v-if="activeView === 'dashboard'">
        <section class="hero-row">
          <div><p class="eyebrow">LUNDI 14 DÉCEMBRE 2026</p><h1>Bonjour Ryan, <em>voici le point.</em></h1><p class="hero-subtitle">Suivez l’activité des colis et la capacité des relais en un seul endroit.</p></div>
          <button class="primary-button" :disabled="loading" @click="refreshAll"><RefreshCw :size="17" :class="{ spin: loading }" /> Actualiser les données</button>
        </section>

        <div class="api-banner" :class="`api-${apiState}`"><div class="api-indicator"><span></span>{{ apiState === "online" ? "Connecté à l’API" : apiState === "error" ? "Connexion à vérifier" : "Mode aperçu" }}</div><span>{{ apiMessage }}</span><button v-if="apiState === 'error'" @click="refreshAll">Réessayer</button></div>

        <section class="kpi-grid">
          <article class="kpi-card"><div class="kpi-head"><span>Total colis</span><div class="kpi-icon blue"><Archive :size="18" /></div></div><strong>{{ stats.colis_total }}</strong><div class="kpi-foot positive"><ArrowUpRight :size="15" /> 12,4 % <span>vs mois dernier</span></div></article>
          <article class="kpi-card"><div class="kpi-head"><span>Colis déposés</span><div class="kpi-icon amber"><PackageCheck :size="18" /></div></div><strong>{{ stats.colis_par_statut?.DEPOSE || 0 }}</strong><div class="kpi-foot neutral"><Activity :size="15" /> {{ stats.colis_par_statut?.ENREGISTRE || 0 }} <span>en attente de dépôt</span></div></article>
          <article class="kpi-card"><div class="kpi-head"><span>Retraits effectués</span><div class="kpi-icon green"><CheckCircle2 :size="18" /></div></div><strong>{{ stats.colis_retires }}</strong><div class="kpi-foot positive"><ArrowUpRight :size="15" /> 8,7 % <span>vs mois dernier</span></div></article>
          <article class="kpi-card"><div class="kpi-head"><span>Occupation relais</span><div class="kpi-icon violet"><Warehouse :size="18" /></div></div><strong>{{ occupationPercent }}<small>%</small></strong><div class="progress-line"><span :style="{ width: `${occupationPercent}%` }"></span></div><div class="kpi-foot neutral">{{ stats.places_disponibles }} places disponibles</div></article>
        </section>

        <section class="section-heading"><div><h2>Vue d’ensemble</h2><p>Répartition actuelle des colis et capacité des points relais.</p></div><span class="last-sync"><Clock3 :size="15" /> Mis à jour à l’instant</span></section>
        <section class="overview-grid">
          <article class="panel status-panel"><div class="panel-heading"><div><h3>Statut des colis</h3><p>Distribution par étape du parcours</p></div><button class="small-button" @click="activeView = 'analyses'"><BarChart3 :size="15" /> Détails</button></div><div class="status-list"><div v-for="row in statusRows" :key="row.key" class="status-row"><div class="status-label"><span class="status-bullet" :class="row.tone"></span><span>{{ row.label }}</span><strong>{{ row.value }}</strong></div><div class="bar-track"><span :class="row.tone" :style="{ width: `${row.width}%` }"></span></div></div></div></article>
          <article class="panel occupancy-panel"><div class="panel-heading"><div><h3>Capacité des relais</h3><p>Occupation consolidée</p></div><div class="panel-icon"><Warehouse :size="18" /></div></div><div class="occupancy-main"><div class="gauge" :style="{ '--percent': `${occupationPercent * 3.6}deg` }"><div><strong>{{ occupationPercent }}<small>%</small></strong><span>occupé</span></div></div><div class="occupancy-copy"><div><span class="legend-dot navy"></span><span>Places occupées</span><strong>{{ stats.occupation_totale }}</strong></div><div><span class="legend-dot light"></span><span>Places disponibles</span><strong>{{ stats.places_disponibles }}</strong></div><div class="capacity-total"><span>Capacité totale</span><strong>{{ stats.capacite_totale }}</strong></div></div></div></article>
        </section>

        <section class="lower-grid">
          <article class="panel tracking-panel"><div class="panel-heading"><div><h3>Suivi d’un colis</h3><p>Consultez la chronologie complète d’un colis.</p></div><Truck :size="19" class="heading-icon" /></div><form class="tracking-search" @submit.prevent="loadTracking"><label for="package-id">Identifiant du colis</label><div><input id="package-id" v-model="packageId" placeholder="Ex. 1" /><button class="primary-button compact" type="submit"><Search :size="16" /> Rechercher</button></div></form><div class="tracking-ref"><div class="tracking-box-icon"><Box :size="20" /></div><div><span>Référence suivie</span><strong>{{ tracking.reference }}</strong></div><span class="pill" :class="statusMeta[tracking.statut]?.tone">{{ statusLabel(tracking.statut) }}</span></div><div class="timeline"><div v-for="(event, index) in timeline" :key="event.id" class="timeline-item"><div class="timeline-marker" :class="index === timeline.length - 1 ? 'current' : ''"><CheckCircle2 :size="15" /></div><div class="timeline-content"><strong>{{ statusLabel(event.nouveau_statut) }}</strong><span>{{ event.operateur_username || "Système" }} · {{ formatDate(event.cree_le) }}</span></div></div></div></article>
          <article class="panel connection-panel"><div class="panel-heading"><div><h3>Connexion API</h3><p>Connectez le tableau de bord aux données réelles.</p></div><Zap :size="19" class="heading-icon" /></div><label for="token">Token JWT</label><textarea id="token" v-model="token" rows="4" placeholder="Collez votre token d’accès JWT"></textarea><button class="secondary-button" @click="saveToken"><CheckCircle2 :size="16" /> Enregistrer le token</button><div class="connection-note"><CircleAlert :size="16" /><span>Le token est conservé uniquement dans le stockage local de ce navigateur.</span></div></article>
        </section>
        </template>

        <template v-else-if="activeView === 'colis'">
          <section class="hero-row"><div><p class="eyebrow">REGISTRE OPÉRATIONNEL</p><h1>Suivi des <em>colis.</em></h1><p class="hero-subtitle">Consultez les références et l’état actuel de chaque colis.</p></div><button class="primary-button" @click="refreshAll"><RefreshCw :size="17" /> Actualiser</button></section>
          <section class="panel table-panel"><div class="panel-heading"><div><h3>Colis enregistrés</h3><p>{{ packages.length }} éléments affichés dans votre périmètre.</p></div><Archive :size="19" class="heading-icon" /></div><div class="data-table"><div class="table-row table-head"><span>Référence</span><span>Client</span><span>Point relais</span><span>Statut</span><span>Action</span></div><div v-for="item in packages" :key="item.id" class="table-row"><span class="reference-cell"><Box :size="15" />{{ item.reference }}</span><span>{{ item.client?.username || item.client || "—" }}</span><span>{{ item.relais?.nom || item.relais || "—" }}</span><span><b class="pill" :class="statusMeta[item.statut]?.tone">{{ statusLabel(item.statut) }}</b></span><button class="row-action" @click="packageId = String(item.id); activeView = 'dashboard'; loadTracking()">Voir le suivi <ChevronRight :size="14" /></button></div></div></section>
        </template>

        <template v-else-if="activeView === 'relais'">
          <section class="hero-row"><div><p class="eyebrow">RÉSEAU DE PROXIMITÉ</p><h1>Points <em>relais.</em></h1><p class="hero-subtitle">Surveillez la capacité disponible et l’activité de chaque relais.</p></div><button class="primary-button" @click="refreshAll"><RefreshCw :size="17" /> Actualiser</button></section>
          <section class="relay-grid"><article v-for="relay in relays" :key="relay.id" class="panel relay-card"><div class="relay-card-head"><div class="relay-pin"><MapPin :size="17" /></div><span class="relay-state" :class="relay.actif ? 'active-state' : 'inactive-state'">{{ relay.actif ? 'Actif' : 'Inactif' }}</span></div><h3>{{ relay.nom }}</h3><p>{{ relay.quartier || '—' }}</p><div class="relay-capacity"><span>Occupation</span><strong>{{ relay.occupation }} / {{ relay.capacite }}</strong></div><div class="bar-track"><span class="blue" :style="{ width: `${relay.capacite ? (relay.occupation / relay.capacite) * 100 : 0}%` }"></span></div><div class="relay-foot"><span><Warehouse :size="14" /> {{ relay.capacite - relay.occupation }} places libres</span><ChevronRight :size="15" /></div></article></section>
        </template>

        <template v-else-if="activeView === 'analyses'">
          <section class="hero-row"><div><p class="eyebrow">PILOTAGE & PERFORMANCE</p><h1>Analyses <em>opérationnelles.</em></h1><p class="hero-subtitle">Les indicateurs qui permettent d’anticiper les besoins du réseau.</p></div><button class="primary-button" @click="refreshAll"><RefreshCw :size="17" /> Actualiser</button></section>
          <section class="kpi-grid"><article class="kpi-card"><div class="kpi-head"><span>Capacité totale</span><div class="kpi-icon violet"><Warehouse :size="18" /></div></div><strong>{{ stats.capacite_totale }}</strong><div class="kpi-foot neutral">places dans le réseau</div></article><article class="kpi-card"><div class="kpi-head"><span>Places libres</span><div class="kpi-icon green"><CheckCircle2 :size="18" /></div></div><strong>{{ stats.places_disponibles }}</strong><div class="kpi-foot positive">capacité mobilisable</div></article><article class="kpi-card"><div class="kpi-head"><span>Colis expirés</span><div class="kpi-icon amber"><CircleAlert :size="18" /></div></div><strong>{{ stats.colis_par_statut?.EXPIRE || 0 }}</strong><div class="kpi-foot neutral">à traiter par le réseau</div></article><article class="kpi-card"><div class="kpi-head"><span>Retours</span><div class="kpi-icon blue"><RefreshCw :size="18" /></div></div><strong>{{ stats.colis_par_statut?.RETOURNE || 0 }}</strong><div class="kpi-foot neutral">colis retournés</div></article></section><section class="panel analysis-panel"><div class="panel-heading"><div><h3>Répartition par statut</h3><p>Une lecture rapide de la charge opérationnelle.</p></div><BarChart3 :size="19" class="heading-icon" /></div><div class="analysis-bars"><div v-for="row in statusRows" :key="`analysis-${row.key}`" class="analysis-row"><div><span>{{ row.label }}</span><strong>{{ row.value }}</strong></div><div class="bar-track"><span :class="row.tone" :style="{ width: `${row.width}%` }"></span></div></div></div></section>
        </template>

        <template v-else>
          <section class="hero-row"><div><p class="eyebrow">CONFIGURATION DU CENTRE</p><h1>Paramètres <em>du compte.</em></h1><p class="hero-subtitle">Gérez la connexion à l’API et votre session de travail.</p></div></section>
          <section class="panel settings-panel"><div class="panel-heading"><div><h3>Connexion API</h3><p>Le token est conservé uniquement dans ce navigateur.</p></div><Settings2 :size="19" class="heading-icon" /></div><label for="settings-token">Token JWT</label><textarea id="settings-token" v-model="token" rows="5" placeholder="Collez votre token d’accès JWT"></textarea><div class="settings-actions"><button class="primary-button compact" @click="saveToken"><CheckCircle2 :size="16" /> Enregistrer et synchroniser</button><button class="small-button" @click="logout">Réinitialiser la session</button></div></section>
        </template>

        <footer class="footer"><span>RelaisColis CM · Centre de pilotage</span><span>API {{ apiState === "online" ? "connectée" : "en aperçu" }} · v0.1</span></footer>
      </div>
    </main>
  </div>
</template>
