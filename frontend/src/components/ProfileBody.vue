<script setup>
import { useRouter } from "vue-router";
import { ChevronRight, LogOut, Mail, ShieldCheck } from "@lucide/vue";
import { auth } from "../store/auth.js";

const router = useRouter();

function initials() {
  const u = auth.state.user;
  if (!u) return "?";
  const a = (u.first_name || u.username || "?")[0];
  const b = (u.last_name || "")[0] || "";
  return (a + b).toUpperCase();
}

function logout() {
  auth.logout();
  router.push({ name: "login" });
}
</script>

<template>
  <div class="profile-head">
    <div class="avatar-lg">{{ initials() }}</div>
    <strong>{{ auth.state.user?.first_name }} {{ auth.state.user?.last_name }}</strong>
    <span>{{ auth.state.user?.username }}</span>
    <span class="pill pill-DEPOSE">{{ auth.state.user?.role_label }}</span>
  </div>

  <div class="card" style="margin-bottom: 14px;">
    <div class="menu-list">
      <div class="menu-item">
        <div class="glyph"><Mail :size="16" /></div>
        <div class="body"><strong>{{ auth.state.user?.email || "—" }}</strong><span>Adresse e-mail</span></div>
      </div>
      <div class="menu-item">
        <div class="glyph"><ShieldCheck :size="16" /></div>
        <div class="body"><strong>{{ auth.state.user?.role_label }}</strong><span>Rôle du compte</span></div>
      </div>
    </div>
  </div>

  <div class="card">
    <div class="menu-list">
      <button class="menu-item danger" @click="logout">
        <div class="glyph"><LogOut :size="16" /></div>
        <div class="body"><strong>Se déconnecter</strong></div>
        <ChevronRight :size="16" />
      </button>
    </div>
  </div>
</template>
