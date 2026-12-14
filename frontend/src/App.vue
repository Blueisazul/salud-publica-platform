<script setup lang="ts">
import { computed } from "vue";
import { RouterView } from "vue-router";
import AppFooter from "./components/AppFooter.vue";
import AppHeader from "./components/AppHeader.vue";
import { validateAuthorizedPmtilesUrl } from "./services/pmtilesAdapter";

const hasAuthorizedPmtiles = computed(
  () => validateAuthorizedPmtilesUrl(import.meta.env?.VITE_PMTILES_URL as string | undefined).valid,
);
</script>

<template>
  <div class="flex min-h-screen flex-col bg-surface-base text-text-primary">
    <AppHeader />
    <main id="contenido-principal" tabindex="-1" class="mx-auto w-full max-w-6xl flex-1 px-4 py-6">
      <RouterView />
    </main>
    <AppFooter :show-osm-attribution="hasAuthorizedPmtiles" />
  </div>
</template>
