<script setup lang="ts">
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'

const router = useRouter()
const auth = useAuthStore()

const username = ref('')
const password = ref('')
const loading = ref(false)
const showPassword = ref(false)
const errorMessage = ref('')

async function handleLogin() {
  errorMessage.value = ''

  if (!username.value.trim() || !password.value) {
    errorMessage.value = 'Veuillez renseigner tous les champs.'
    return
  }

  loading.value = true

  try {
    await auth.login(username.value.trim(), password.value)

    if (auth.user?.role === 'CLIENT') {
      await router.push('/suivi')
    } else {
      await router.push('/')
    }
  } catch {
    errorMessage.value = 'Identifiants incorrects ou erreur de connexion.'
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <main class="login-page">
    <section class="login-container">

      <div class="login-brand">
        <div class="brand-icon">RC</div>
        <h1>RelaisColis<span>CM</span></h1>
        <p>La gestion intelligente de vos colis</p>
      </div>

      <div class="login-card">
        <div class="login-heading">
          <h2>Bienvenue</h2>
          <p>Connectez-vous à votre espace personnel.</p>
        </div>

        <form @submit.prevent="handleLogin">

          <div class="form-group">
            <label for="username">Nom d'utilisateur</label>
            <input
              id="username"
              v-model="username"
              type="text"
              placeholder="Entrez votre identifiant"
              autocomplete="username"
              required
            />
          </div>

          <div class="form-group">
            <label for="password">Mot de passe</label>

            <div class="password-wrapper">
              <input
                id="password"
                v-model="password"
                :type="showPassword ? 'text' : 'password'"
                placeholder="Entrez votre mot de passe"
                autocomplete="current-password"
                required
              />

              <button
                type="button"
                class="password-toggle"
                @click="showPassword = !showPassword"
              >
                {{ showPassword ? 'Masquer' : 'Afficher' }}
              </button>
            </div>
          </div>

          <div v-if="errorMessage" class="error-message">
            {{ errorMessage }}
          </div>

          <button
            type="submit"
            class="login-button"
            :disabled="loading"
          >
            {{ loading ? 'Connexion en cours...' : 'Se connecter' }}
          </button>

        </form>
      </div>

      <footer class="login-footer">
        © 2026 RelaisColis-CM. Tous droits réservés.
      </footer>

    </section>
  </main>
</template>

<style scoped>
.login-page {
  min-height: 100vh;
  display: flex;
  justify-content: center;
  align-items: center;
  padding: 30px 20px;
  background: #f3f6fb;
}

.login-container {
  width: 100%;
  max-width: 430px;
}

.login-brand {
  text-align: center;
  margin-bottom: 30px;
}

.brand-icon {
  width: 55px;
  height: 55px;
  margin: 0 auto 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 15px;
  background: #2563eb;
  color: white;
  font-size: 20px;
  font-weight: 800;
}

.login-brand h1 {
  font-size: 27px;
  color: #172554;
  margin: 0;
}

.login-brand h1 span {
  color: #2563eb;
}

.login-brand p {
  color: #64748b;
  font-size: 14px;
  margin-top: 8px;
}

.login-card {
  background: white;
  padding: 35px;
  border-radius: 16px;
  box-shadow: 0 10px 35px rgba(15, 23, 42, 0.07);
}

.login-heading {
  margin-bottom: 28px;
}

.login-heading h2 {
  color: #172554;
  font-size: 23px;
  margin-bottom: 8px;
}

.login-heading p {
  color: #64748b;
  font-size: 14px;
}

.form-group {
  margin-bottom: 20px;
}

.form-group label {
  display: block;
  margin-bottom: 9px;
  color: #334155;
  font-size: 14px;
  font-weight: 600;
}

.form-group input {
  width: 100%;
  height: 48px;
  padding: 0 14px;
  border: 1px solid #dbe2ea;
  border-radius: 8px;
  outline: none;
  font-size: 14px;
  background: white;
  color: #172554;
}

.form-group input:focus {
  border-color: #2563eb;
  box-shadow: 0 0 0 3px rgba(37, 99, 235, 0.1);
}

.password-wrapper {
  position: relative;
}

.password-wrapper input {
  padding-right: 85px;
}

.password-toggle {
  position: absolute;
  right: 10px;
  top: 50%;
  transform: translateY(-50%);
  border: none;
  background: transparent;
  color: #2563eb;
  font-size: 12px;
  cursor: pointer;
}

.login-button {
  width: 100%;
  height: 49px;
  margin-top: 8px;
  border: none;
  border-radius: 8px;
  background: #2563eb;
  color: white;
  font-size: 15px;
  font-weight: 600;
  cursor: pointer;
  transition: background 0.2s;
}

.login-button:hover {
  background: #1d4ed8;
}

.login-button:disabled {
  opacity: 0.65;
  cursor: not-allowed;
}

.error-message {
  padding: 12px;
  margin-bottom: 12px;
  border-radius: 7px;
  background: #fef2f2;
  color: #dc2626;
  font-size: 13px;
}

.login-footer {
  text-align: center;
  margin-top: 25px;
  color: #94a3b8;
  font-size: 12px;
}

@media (max-width: 480px) {
  .login-card {
    padding: 25px 20px;
  }
}
</style>

