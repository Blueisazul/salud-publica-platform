<script setup lang="ts">
import { computed } from "vue";

const props = defineProps<{
  validityStatus: string;
}>();

const presentation = computed(() => {
  switch (props.validityStatus) {
    case "VIGENTE":
      return {
        label: "Vigente (verificada)",
        icon: "✓",
        classes: "border-status-success-border bg-status-success-bg text-status-success-text",
      };
    case "MODIFICADA":
      return {
        label: "Modificada",
        icon: "!",
        classes: "border-status-warning-border bg-status-warning-bg text-status-warning-text",
      };
    case "DEROGADA":
      return {
        label: "Derogada",
        icon: "✕",
        classes: "border-status-error-border bg-status-error-bg text-status-error-text",
      };
    case "NO_VERIFICADA":
    default:
      return {
        label: "Vigencia no verificada",
        icon: "?",
        classes: "border-status-unverified-border bg-status-unverified-bg text-status-unverified-text",
      };
  }
});
</script>

<template>
  <span
    class="inline-flex items-center gap-1.5 rounded-full border px-2.5 py-0.5 text-xs font-semibold"
    :class="presentation.classes"
  >
    <span aria-hidden="true">{{ presentation.icon }}</span>
    <span>{{ presentation.label }}</span>
  </span>
</template>
