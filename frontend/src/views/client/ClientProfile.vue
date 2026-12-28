<script setup>
import { useRouter } from "vue-router";
import { Box, Clock3, Plus, Search, User } from "@lucide/vue";
import AppShell from "../../components/AppShell.vue";
import ProfileBody from "../../components/ProfileBody.vue";

const router = useRouter();
</script>

<template>
  <AppShell greeting="Mon compte" name="Profil">
    <ProfileBody />

    <template #nav>
      <RouterLink :to="{ name: 'client-home' }" class="nav-link"><Box :size="18" /> Accueil</RouterLink>
      <RouterLink :to="{ name: 'client-history' }" class="nav-link"><Clock3 :size="18" /> Historique</RouterLink>
      <div class="nav-fab-slot">
        <button class="nav-fab" @click="router.push({ name: 'client-new' })" aria-label="Nouveau colis"><Plus :size="22" /></button>
      </div>
      <RouterLink :to="{ name: 'client-tracking' }" class="nav-link"><Search :size="18" /> Suivi</RouterLink>
      <RouterLink :to="{ name: 'client-profile' }" class="nav-link active"><User :size="18" /> Profil</RouterLink>
    </template>
  </AppShell>
</template>
