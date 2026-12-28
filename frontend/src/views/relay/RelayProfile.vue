<script setup>
import { RouterLink } from "vue-router";
import { BarChart3, Box, Clock3, RefreshCw, User } from "@lucide/vue";
import AppShell from "../../components/AppShell.vue";
import ProfileBody from "../../components/ProfileBody.vue";
</script>

<template>
  <AppShell greeting="Mon compte" name="Profil">
    <ProfileBody />

    <template #nav>
      <RouterLink :to="{ name: 'relay-home' }" class="nav-link"><Box :size="18" /> Accueil</RouterLink>
      <RouterLink :to="{ name: 'relay-history' }" class="nav-link"><Clock3 :size="18" /> Historique</RouterLink>
      <div class="nav-fab-slot">
        <button class="nav-fab" disabled aria-label="Actualiser"><RefreshCw :size="22" /></button>
      </div>
      <RouterLink :to="{ name: 'relay-stats' }" class="nav-link"><BarChart3 :size="18" /> Stats</RouterLink>
      <RouterLink :to="{ name: 'relay-profile' }" class="nav-link active"><User :size="18" /> Profil</RouterLink>
    </template>
  </AppShell>
</template>
