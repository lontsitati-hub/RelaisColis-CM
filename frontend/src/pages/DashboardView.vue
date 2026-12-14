<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import api from '@/services/api'

const router = useRouter()
const auth = useAuthStore()

interface ColisStats {
  total: number
  enregistres: number
  deposes: number
  retires: number
  expires: number
  retournes: number
}

interface RelaisStats {
  id: number
  nom: string
  capacite: number
  occupation: number
  places_disponibles: number
  taux_occupation: number
}

interface DashboardStats {
  colis: ColisStats
  relais: RelaisStats[]
}

const stats = ref<DashboardStats>({
  colis: {
    total: 0,
    enregistres: 0,
    deposes: 0,
    retires: 0,
    expires: 0,
    retournes: 0,
  },
  relais: [],
})

const loading = ref(false)
const errorMessage = ref('')
const lastUpdate = ref('')

const userName = computed(() => {
  const user = auth.user
  return user ? `${user.first_name} ${user.last_name}`.trim() || user.username : 'Utilisateur'
})

const roleLabel = computed(() => {
  const roles: Record<string, string> = {
    ADMIN: 'Administrateur',
    MANAGER: 'Gestionnaire',
    RELAY_MANAGER: 'Responsable de relais',
    CLIENT: 'Client',
    COURIER: 'Livreur',
  }

  return roles[auth.user?.role || ''] || 'Utilisateur'
})

const indicators = computed(() => [
  {
    label: 'Total des colis',
    value: stats.value.colis.total,
    icon: '📦',
    color: 'blue',
  },
  {
    label: 'Colis enregistrés',
    value: stats.value.colis.enregistres,
    icon: '📝',
    color: 'purple',
  },
  {
    label: 'Colis déposés',
    value: stats.value.colis.deposes,
    icon: '📥',
    color: 'green',
  },
  {
    label: 'Colis retirés',
    value: stats.value.colis.retires,
    icon: '📤',
    color: 'cyan',
  },
  {
    label: 'Colis expirés',
    value: stats.value.colis.expires,
    icon: '⏰',
    color: 'orange',
  },
  {
    label: 'Colis retournés',
    value: stats.value.colis.retournes,
    icon: '↩',
    color: 'red',
  },
])

async function loadStatistics() {
  loading.value = true
  errorMessage.value = ''

  try {
    const response = await api.get('/statistiques/')
    stats.value = response.data.data ?? response.data
    lastUpdate.value = new Date().toLocaleTimeString('fr-FR')
  } catch (error: any) {
    errorMessage.value =
      error.response?.data?.detail ||
      'Impossible de récupérer les statistiques. Vérifiez votre connexion.'
  } finally {
    loading.value = false
  }
}

async function logout() {
  auth.logout()
  await router.push('/login')
}

function occupancyColor(rate: number) {
  if (rate >= 90) return 'danger'
  if (rate >= 70) return 'warning'
  return 'success'
}

onMounted(loadStatistics)
</script>

<template>
  <div class="dashboard-layout">

    <aside class="sidebar">
      <div class="sidebar-brand">
        <div class="brand-logo">RC</div>
        <div>
          <h2>RelaisColis<span>CM</span></h2>
          <small>Administration</small>
        </div>
      </div>

      <div class="sidebar-section">
        <span class="section-label">MENU PRINCIPAL</span>

        <nav>
          <a href="#" class="nav-item active">
            <span>▦</span>
            Tableau de bord
          </a>

          <a href="#" class="nav-item">
            <span>📦</span>
            Gestion des colis
          </a>

          <a href="#" class="nav-item">
            <span>📍</span>
            Points relais
          </a>

          <a href="#" class="nav-item">
            <span>↩</span>
            Gestion des retours
          </a>

          <a href="#" class="nav-item">
            <span>📊</span>
            Statistiques
          </a>
        </nav>
      </div>

      <div class="sidebar-bottom">
        <div class="sidebar-user">
          <div class="avatar">{{ userName.charAt(0).toUpperCase() }}</div>
          <div>
            <strong>{{ userName }}</strong>
            <small>{{ roleLabel }}</small>
          </div>
        </div>

        <button class="logout-button" @click="logout">
          <span>↪</span>
          Déconnexion
        </button>
      </div>
    </aside>

    <main class="main-content">

      <header class="topbar">
        <div>
          <h1>Tableau de bord</h1>
          <p>Vue générale de votre activité.</p>
        </div>

        <div class="topbar-right">
          <div class="user-info">
            <div class="avatar">{{ userName.charAt(0).toUpperCase() }}</div>
            <div>
              <strong>{{ userName }}</strong>
              <small>{{ roleLabel }}</small>
            </div>
          </div>
        </div>
      </header>

      <section class="dashboard-body">

        <div class="welcome-banner">
          <div>
            <h2>Bienvenue, {{ userName }} !</h2>
            <p>Voici un aperçu de l'activité de votre plateforme.</p>
          </div>

          <button class="refresh-button" @click="loadStatistics" :disabled="loading">
            <span>{{ loading ? '↻' : '⟳' }}</span>
            {{ loading ? 'Actualisation...' : 'Actualiser' }}
          </button>
        </div>

        <div v-if="errorMessage" class="error-banner">
          {{ errorMessage }}
        </div>

        <div class="section-heading">
          <div>
            <h3>Indicateurs clés</h3>
            <p>Suivi global des colis</p>
          </div>
          <span v-if="lastUpdate" class="update-time">
            Mis à jour à {{ lastUpdate }}
          </span>
        </div>

        <section class="stats-grid">
          <article
            v-for="item in indicators"
            :key="item.label"
            class="stat-card"
          >
            <div class="stat-top">
              <span>{{ item.label }}</span>
              <div class="stat-icon" :class="item.color">
                {{ item.icon }}
              </div>
            </div>

            <div class="stat-value">
              {{ loading ? '...' : item.value }}
            </div>

            <div class="stat-footer">
              Données de la plateforme
            </div>
          </article>
        </section>

        <section class="relay-section">
          <div class="section-heading">
            <div>
              <h3>Occupation des points relais</h3>
              <p>Suivi de la capacité de stockage</p>
            </div>
            <span class="relay-count">
              {{ stats.relais.length }} point(s) relais
            </span>
          </div>

          <div class="table-container">
            <table>
              <thead>
                <tr>
                  <th>POINT RELAIS</th>
                  <th>CAPACITÉ</th>
                  <th>OCCUPATION</th>
                  <th>PLACES DISPONIBLES</th>
                  <th>TAUX D'OCCUPATION</th>
                </tr>
              </thead>

              <tbody>
                <tr v-for="relais in stats.relais" :key="relais.id">
                  <td>
                    <strong>{{ relais.nom }}</strong>
                  </td>

                  <td>{{ relais.capacite }}</td>

                  <td>{{ relais.occupation }}</td>

                  <td>
                    <span class="available">
                      {{ relais.places_disponibles }}
                    </span>
                  </td>

                  <td>
                    <div class="occupancy">
                      <div class="progress-track">
                        <div
                          class="progress-bar"
                          :class="occupancyColor(relais.taux_occupation)"
                          :style="{ width: `${Math.min(relais.taux_occupation, 100)}%` }"
                        ></div>
                      </div>

                      <strong>{{ relais.taux_occupation }} %</strong>
                    </div>
                  </td>
                </tr>

                <tr v-if="!stats.relais.length">
                  <td colspan="5" class="empty-state">
                    Aucun point relais disponible.
                  </td>
                </tr>
              </tbody>
            </table>
          </div>
        </section>

        <footer class="dashboard-footer">
          © 2026 RelaisColis-CM — Plateforme de gestion des colis.
        </footer>

      </section>
    </main>
  </div>
</template>

<style scoped>
* {
  box-sizing: border-box;
}

.dashboard-layout {
  min-height: 100vh;
  display: flex;
  background: #f5f7fb;
  color: #172554;
}

.sidebar {
  width: 255px;
  min-height: 100vh;
  background: #172554;
  color: white;
  display: flex;
  flex-direction: column;
  flex-shrink: 0;
}

.sidebar-brand {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 27px 20px;
  border-bottom: 1px solid rgba(255,255,255,.1);
}

.brand-logo {
  width: 42px;
  height: 42px;
  border-radius: 12px;
  display: grid;
  place-items: center;
  background: #2563eb;
  font-weight: 800;
}

.sidebar-brand h2 {
  font-size: 17px;
  margin: 0;
}

.sidebar-brand h2 span {
  color: #60a5fa;
}

.sidebar-brand small {
  display: block;
  color: #94a3b8;
  margin-top: 5px;
}

.sidebar-section {
  padding: 30px 15px;
}

.section-label {
  font-size: 10px;
  letter-spacing: 1.2px;
  color: #94a3b8;
  padding-left: 10px;
}

.sidebar nav {
  margin-top: 18px;
}

.nav-item {
  display: flex;
  align-items: center;
  gap: 13px;
  padding: 13px 12px;
  margin-bottom: 7px;
  border-radius: 8px;
  text-decoration: none;
  color: #cbd5e1;
  font-size: 13px;
  transition: .2s;
}

.nav-item span {
  width: 20px;
  text-align: center;
}

.nav-item:hover,
.nav-item.active {
  background: #2563eb;
  color: white;
}

.sidebar-bottom {
  margin-top: auto;
  padding: 20px 15px;
  border-top: 1px solid rgba(255,255,255,.1);
}

.sidebar-user,
.user-info {
  display: flex;
  align-items: center;
  gap: 11px;
}

.sidebar-user strong,
.user-info strong {
  display: block;
  font-size: 12px;
}

.sidebar-user small,
.user-info small {
  display: block;
  font-size: 11px;
  color: #94a3b8;
  margin-top: 4px;
}

.avatar {
  width: 36px;
  height: 36px;
  flex-shrink: 0;
  border-radius: 50%;
  background: #dbeafe;
  color: #1d4ed8;
  display: grid;
  place-items: center;
  font-weight: 700;
}

.logout-button {
  width: 100%;
  padding: 12px;
  margin-top: 22px;
  border: 1px solid rgba(255,255,255,.15);
  border-radius: 8px;
  background: transparent;
  color: #cbd5e1;
  text-align: left;
  cursor: pointer;
}

.logout-button:hover {
  background: rgba(255,255,255,.1);
}

.logout-button span {
  margin-right: 10px;
}

.main-content {
  flex: 1;
  min-width: 0;
}

.topbar {
  height: 85px;
  padding: 0 35px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  background: white;
  border-bottom: 1px solid #e2e8f0;
}

.topbar h1 {
  font-size: 21px;
  margin: 0;
}

.topbar p,
.section-heading p {
  color: #64748b;
  font-size: 12px;
  margin-top: 6px;
}

.dashboard-body {
  padding: 30px 35px;
  max-width: 1600px;
  margin: auto;
}

.welcome-banner {
  background: linear-gradient(110deg, #1d4ed8, #3b82f6);
  color: white;
  padding: 25px 28px;
  border-radius: 12px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 15px;
}

.welcome-banner h2 {
  font-size: 19px;
  margin-bottom: 8px;
}

.welcome-banner p {
  font-size: 13px;
  opacity: .85;
}

.refresh-button {
  border: 1px solid rgba(255,255,255,.5);
  padding: 11px 15px;
  border-radius: 7px;
  background: white;
  color: #1d4ed8;
  cursor: pointer;
  font-weight: 600;
}

.refresh-button:disabled {
  opacity: .7;
}

.section-heading {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin: 30px 0 17px;
}

.section-heading h3 {
  font-size: 16px;
  margin: 0;
}

.update-time,
.relay-count {
  font-size: 11px;
  color: #64748b;
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 17px;
}

.stat-card {
  background: white;
  border: 1px solid #e9eef5;
  border-radius: 11px;
  padding: 20px;
  box-shadow: 0 3px 12px rgba(15,23,42,.025);
}

.stat-top {
  display: flex;
  justify-content: space-between;
  align-items: center;
  color: #64748b;
  font-size: 12px;
}

.stat-icon {
  width: 37px;
  height: 37px;
  display: grid;
  place-items: center;
  border-radius: 9px;
  font-size: 16px;
}

.blue { background: #dbeafe; }
.purple { background: #ede9fe; }
.green { background: #dcfce7; }
.cyan { background: #cffafe; }
.orange { background: #ffedd5; }
.red { background: #fee2e2; }

.stat-value {
  font-size: 29px;
  font-weight: 750;
  margin: 16px 0 8px;
}

.stat-footer {
  color: #94a3b8;
  font-size: 10px;
}

.relay-section {
  margin-top: 35px;
}

.table-container {
  background: white;
  border: 1px solid #e9eef5;
  border-radius: 11px;
  overflow-x: auto;
}

table {
  width: 100%;
  border-collapse: collapse;
  min-width: 700px;
}

th {
  text-align: left;
  padding: 16px;
  background: #f8fafc;
  color: #64748b;
  font-size: 10px;
  letter-spacing: .5px;
}

td {
  padding: 17px 16px;
  border-top: 1px solid #edf0f5;
  font-size: 12px;
}

.available {
  color: #16a34a;
  font-weight: 700;
}

.occupancy {
  display: flex;
  align-items: center;
  gap: 10px;
}

.progress-track {
  width: 90px;
  height: 7px;
  background: #e2e8f0;
  border-radius: 10px;
  overflow: hidden;
}

.progress-bar {
  height: 100%;
  border-radius: 10px;
}

.progress-bar.success { background: #22c55e; }
.progress-bar.warning { background: #f59e0b; }
.progress-bar.danger { background: #ef4444; }

.empty-state {
  text-align: center;
  padding: 35px;
  color: #94a3b8;
}

.error-banner {
  padding: 14px;
  margin-top: 20px;
  border-radius: 8px;
  background: #fef2f2;
  color: #b91c1c;
  font-size: 13px;
}

.dashboard-footer {
  text-align: center;
  padding: 30px 0 10px;
  color: #94a3b8;
  font-size: 11px;
}

@media (max-width: 1000px) {
  .sidebar {
    width: 210px;
  }

  .stats-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}

@media (max-width: 650px) {
  .sidebar {
    display: none;
  }

  .topbar {
    padding: 0 18px;
  }

  .dashboard-body {
    padding: 20px 15px;
  }

  .stats-grid {
    grid-template-columns: 1fr;
  }

  .welcome-banner {
    align-items: flex-start;
    flex-direction: column;
  }

  .update-time {
    display: none;
  }
}
</style>
