<script setup>
import { ref } from "vue";
import { useRouter } from "vue-router";
import { Box, CircleAlert, LogIn } from "@lucide/vue";
import { auth } from "../store/auth.js";
import { ApiError } from "../api.js";
import { ROLE_HOME } from "../router/index.js";

const router = useRouter();
const username = ref("");
const password = ref("");
const loading = ref(false);
const error = ref("");

async function submit() {
  error.value = "";
  loading.value = true;
  try {
    const user = await auth.login(username.value.trim(), password.value);
    router.push({ name: ROLE_HOME[user.role] || "login" });
  } catch (err) {
    error.value = err instanceof ApiError && err.status === 401
      ? "Identifiant ou mot de passe incorrect."
      : "Connexion impossible. Vérifiez que le serveur est démarré.";
  } finally {
    loading.value = false;
  }
}
</script>

<template>
  <div class="auth-screen">
    <div class="card auth-card">
      <div class="auth-brand">
        <div class="mark"><Box :size="18" /></div>
        <div><strong>RelaisColis CM</strong><span>Retrait sécurisé en point relais</span></div>
      </div>

      <h1>Connexion</h1>
      <p class="intro">Connectez-vous avec votre identifiant RelaisColis.</p>

      <form @submit.prevent="submit">
        <div class="field">
          <label for="username">Identifiant</label>
          <input id="username" v-model="username" autocomplete="username" required placeholder="ex. client_demo" />
        </div>
        <div class="field">
          <label for="password">Mot de passe</label>
          <input id="password" v-model="password" type="password" autocomplete="current-password" required placeholder="••••••••" />
        </div>

        <div v-if="error" class="error-banner" style="margin-bottom: 14px;">
          <CircleAlert :size="16" /> {{ error }}
        </div>

        <button class="btn btn-primary btn-block" type="submit" :disabled="loading">
          <LogIn :size="16" /> {{ loading ? "Connexion…" : "Se connecter" }}
        </button>
      </form>

      <p class="api-note" style="margin-top: 18px; text-align: center; color: var(--muted); font-size: 11px;">
        Comptes de démo : pool (client) / responsable_demo / livreur_demo / gestionnaire_demo / admin_demo — mot de passe Demo123!
      </p>
    </div>
  </div>
</template>
