<script setup lang="ts">
import { RouterLink } from "vue-router";
import type { EstablishmentListItem, PaginationMeta } from "../types/establishments";
import { formatIsoDate, formatSectorLabel } from "../utils/confidence";
import ConfidenceBadge from "./ConfidenceBadge.vue";

defineProps<{
  items: EstablishmentListItem[];
  meta: PaginationMeta;
  selectedCodIpress: string | null;
}>();

const emit = defineEmits<{
  (e: "select", codIpress: string): void;
  (e: "change-page", page: number): void;
}>();
</script>

<template>
  <section aria-label="Lista accesible de establecimientos" class="space-y-4">
    <div class="flex flex-wrap items-center justify-between gap-2 text-sm text-text-secondary">
      <p role="status" aria-live="polite">
        Mostrando <strong>{{ items.length }}</strong> de <strong>{{ meta.total }}</strong> establecimientos activos
        <span v-if="meta.total_pages > 0">
          (página {{ meta.page }} de {{ meta.total_pages }}).
        </span>
      </p>
    </div>

    <ul class="space-y-3" role="list">
      <li
        v-for="item in items"
        :key="item.cod_ipress"
        class="rounded-xl border bg-surface-base p-4 transition-colors"
        :class="
          selectedCodIpress === item.cod_ipress
            ? 'border-focus-ring ring-2 ring-focus-ring/30'
            : 'border-border-subtle hover:border-border-strong'
        "
      >
        <div class="flex flex-wrap items-start justify-between gap-3">
          <div class="space-y-1">
            <h2 class="text-base font-bold text-text-primary">
              <RouterLink
                :to="{ name: 'establishment-detail', params: { codIpress: item.cod_ipress } }"
                class="text-link-default underline underline-offset-4 hover:text-link-hover"
              >
                {{ item.name }}
              </RouterLink>
            </h2>
            <p class="text-xs text-text-tertiary">
              Código IPRESS: <strong class="text-text-primary">{{ item.cod_ipress }}</strong>
              <span v-if="item.category"> · Categoría: {{ item.category }}</span>
              <span v-if="item.institution"> · {{ item.institution }}</span>
              <span v-if="item.sector"> ({{ formatSectorLabel(item.sector) }})</span>
            </p>
          </div>

          <ConfidenceBadge
            :confidence-state="item.location.confidence_state"
            :is-mappable="item.location.is_mappable"
          />
        </div>

        <dl class="mt-3 grid grid-cols-1 gap-2 text-sm text-text-secondary sm:grid-cols-2">
          <div>
            <dt class="text-xs font-semibold uppercase tracking-wide text-text-tertiary">
              Dirección
            </dt>
            <dd>{{ item.address || "Dirección no disponible en el registro oficial" }}</dd>
          </div>
          <div>
            <dt class="text-xs font-semibold uppercase tracking-wide text-text-tertiary">
              Ubicación administrativa
            </dt>
            <dd>
              {{ [item.district, item.province, item.department].filter(Boolean).join(" / ") || "No disponible" }}
              <span v-if="item.ubigeo" class="text-xs text-text-tertiary"> (UBIGEO {{ item.ubigeo }})</span>
            </dd>
          </div>
        </dl>

        <p
          v-if="!item.location.is_mappable"
          class="mt-2 rounded-md bg-status-unverified-bg px-3 py-1.5 text-xs text-status-unverified-text"
        >
          {{ item.location.warning_message || "Sin ubicación mapeable validada; consulta la dirección textual." }}
        </p>

        <div class="mt-3 flex flex-wrap items-center justify-between gap-2 border-t border-border-subtle pt-3 text-xs text-text-tertiary">
          <span>
            Fuente: {{ item.provenance.source_name || "RENIPRESS" }}
            · Corte: {{ formatIsoDate(item.provenance.source_snapshot_date) }}
          </span>
          <div class="flex items-center gap-3">
            <button
              v-if="item.location.is_mappable"
              type="button"
              class="rounded-md border border-border-strong bg-surface-base px-2.5 py-1 font-semibold text-text-primary hover:bg-surface-muted"
              :aria-pressed="selectedCodIpress === item.cod_ipress"
              @click="emit('select', item.cod_ipress)"
            >
              {{ selectedCodIpress === item.cod_ipress ? "Seleccionado" : "Resaltar en mapa" }}
            </button>
            <RouterLink
              :to="{ name: 'establishment-detail', params: { codIpress: item.cod_ipress } }"
              class="font-semibold text-link-default underline underline-offset-4 hover:text-link-hover"
            >
              Ver ficha completa
            </RouterLink>
          </div>
        </div>
      </li>
    </ul>

    <nav
      v-if="meta.total_pages > 1"
      aria-label="Paginación de establecimientos"
      class="flex flex-wrap items-center justify-between gap-3 rounded-lg border border-border-subtle bg-surface-subtle px-4 py-3 text-sm"
    >
      <button
        type="button"
        :disabled="meta.page <= 1"
        class="rounded-lg border border-border-strong bg-surface-base px-3 py-1.5 font-semibold text-text-primary hover:bg-surface-muted disabled:opacity-40"
        @click="emit('change-page', meta.page - 1)"
      >
        Anterior
      </button>

      <span aria-current="page" class="font-medium text-text-primary">
        Página {{ meta.page }} de {{ meta.total_pages }}
      </span>

      <button
        type="button"
        :disabled="meta.page >= meta.total_pages"
        class="rounded-lg border border-border-strong bg-surface-base px-3 py-1.5 font-semibold text-text-primary hover:bg-surface-muted disabled:opacity-40"
        @click="emit('change-page', meta.page + 1)"
      >
        Siguiente
      </button>
    </nav>
  </section>
</template>
