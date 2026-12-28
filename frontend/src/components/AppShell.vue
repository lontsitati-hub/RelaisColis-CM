<script setup>
defineProps({
  greeting: { type: String, default: "" },
  name: { type: String, default: "" },
});
</script>

<template>
  <div class="app-shell">
    <header class="app-topbar" v-if="greeting || name">
      <div class="greeting">
        <small>{{ greeting }}</small>
        <strong>{{ name }}</strong>
      </div>
      <slot name="topbar-action" />
    </header>

    <main class="app-main">
      <slot />
    </main>

    <nav class="bottom-nav">
      <slot name="nav" />
    </nav>
  </div>
</template>
