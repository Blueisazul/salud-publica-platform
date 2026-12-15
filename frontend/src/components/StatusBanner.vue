<script setup lang="ts">
import { computed } from "vue";
import type { ApiProblemFieldError } from "../types/establishments";

const props = defineProps<{
  variant: "info" | "warning" | "error" | "unverified";
  title: string;
  message: string;
  fieldErrors?: ApiProblemFieldError[];
  live?: "polite" | "assertive";
}>();

const containerClasses = computed(() => {
  switch (props.variant) {
    case "error":
      return "border-status-error-border bg-status-error-bg text-status-error-text";
    case "warning":
      return "border-status-warning-border bg-status-warning-bg text-status-warning-text";
    case "unverified":
      return "border-status-unverified-border bg-status-unverified-bg text-status-unverified-text";
    case "info":
    default:
      return "border-status-info-border bg-status-info-bg text-status-info-text";
  }
});

const iconSymbol = computed(() => {
  switch (props.variant) {
    case "error":
      return "✕";
    case "warning":
      return "!";
    case "unverified":
      return "⚠";
    case "info":
    default:
      return "i";
  }
});

const roleAttr = computed(() => (props.live === "assertive" || props.variant === "error" ? "alert" : "status"));
</script>

<template>
  <div
    :role="roleAttr"
    :aria-live="live || (variant === 'error' ? 'assertive' : 'polite')"
    class="rounded-lg border-l-4 p-4 text-sm"
    :class="containerClasses"
  >
    <div class="flex items-start gap-3">
      <span
        aria-hidden="true"
        class="mt-0.5 inline-flex h-5 w-5 shrink-0 items-center justify-center rounded-full border border-current text-xs font-bold"
      >
        {{ iconSymbol }}
      </span>
      <div class="space-y-1">
        <p class="font-semibold">{{ title }}</p>
        <p>{{ message }}</p>
        <ul v-if="fieldErrors && fieldErrors.length > 0" class="list-disc pl-5 pt-1 text-xs">
          <li v-for="(err, idx) in fieldErrors" :key="`${err.field}-${idx}`">
            <strong v-if="err.field">{{ err.field }}:</strong> {{ err.message }}
          </li>
        </ul>
      </div>
    </div>
  </div>
</template>
