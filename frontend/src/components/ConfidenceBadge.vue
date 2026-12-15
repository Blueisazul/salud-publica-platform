<script setup lang="ts">
import { computed } from "vue";
import { getConfidencePresentation } from "../utils/confidence";

const props = defineProps<{
  confidenceState: string;
  isMappable: boolean;
}>();

const presentation = computed(() =>
  getConfidencePresentation(props.confidenceState, props.isMappable),
);

const badgeClasses = computed(() => {
  switch (presentation.value.variant) {
    case "success":
      return "border-status-success-border bg-status-success-bg text-status-success-text";
    case "warning":
      return "border-status-warning-border bg-status-warning-bg text-status-warning-text";
    case "error":
      return "border-status-error-border bg-status-error-bg text-status-error-text";
    case "info":
      return "border-status-info-border bg-status-info-bg text-status-info-text";
    case "unverified":
    default:
      return "border-status-unverified-border bg-status-unverified-bg text-status-unverified-text";
  }
});
</script>

<template>
  <span
    class="inline-flex items-center gap-1.5 rounded-full border px-2.5 py-0.5 text-xs font-semibold"
    :class="badgeClasses"
    :title="presentation.description"
  >
    <span aria-hidden="true">{{ presentation.icon }}</span>
    <span>{{ presentation.label }}</span>
  </span>
</template>
