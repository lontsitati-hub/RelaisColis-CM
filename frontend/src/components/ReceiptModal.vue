<script setup>
import { computed } from "vue";
import { CheckCircle2 } from "@lucide/vue";

const props = defineProps({
  type: { type: String, required: true }, // "depot" | "retrait"
  reference: { type: String, required: true },
  date: { type: String, required: true },
  operateur: { type: String, default: "" },
});
defineEmits(["close"]);

const formattedDate = computed(() =>
  new Intl.DateTimeFormat("fr-FR", { dateStyle: "long", timeStyle: "short" }).format(new Date(props.date)),
);
</script>

<template>
  <div class="modal-overlay" @click.self="$emit('close')">
    <div class="modal-card" style="text-align: center; max-width: 360px;">
      <div style="width: 56px; height: 56px; border-radius: 50%; background: var(--green-soft); color: var(--green); display: grid; place-items: center; margin: 0 auto 16px;">
        <CheckCircle2 :size="28" />
      </div>
      <h2 style="font-size: 17px; margin-bottom: 4px;">{{ type === "depot" ? "Dépôt confirmé" : "Retrait confirmé" }}</h2>
      <p style="color: var(--muted); font-size: 13px; margin-bottom: 18px;">Colis {{ reference }}</p>

      <div class="card" style="text-align: left; margin-bottom: 18px;">
        <div class="menu-list">
          <div class="menu-item">
            <div class="body"><strong>{{ formattedDate }}</strong><span>Date et heure</span></div>
          </div>
          <div class="menu-item" v-if="operateur">
            <div class="body"><strong>{{ operateur }}</strong><span>Confirmé par</span></div>
          </div>
        </div>
      </div>

      <button class="btn btn-primary btn-block" @click="$emit('close')">Fermer</button>
    </div>
  </div>
</template>
