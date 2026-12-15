<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref, watch } from "vue";
import { RouterLink, useRoute } from "vue-router";
import { defaultDocumentsApi, type DocumentsApiClient } from "../services/documentsApi";
import type { DocumentDetail } from "../types/documents";
import { SanviaApiError } from "../types/establishments";
import { formatIsoDate } from "../utils/confidence";
import StatusBanner from "../components/StatusBanner.vue";
import ValidityBadge from "../components/ValidityBadge.vue";

const props = withDefaults(
  defineProps<{
    id?: string;
    apiClient?: DocumentsApiClient;
  }>(),
  {
    id: undefined,
    apiClient: () => defaultDocumentsApi,
  },
);

const route = useRoute();
const resolvedId = computed(() => props.id ?? String(route.params.id ?? ""));

const detail = ref<DocumentDetail | null>(null);
const loading = ref(false);
const errorState = ref<SanviaApiError | null>(null);
let controller: AbortController | null = null;

async function fetchDetail(): Promise<void> {
  if (controller) controller.abort();
  const current = new AbortController();
  controller = current;

  loading.value = true;
  errorState.value = null;
  detail.value = null;

  try {
    const res = await props.apiClient.getDocumentDetail(resolvedId.value, current.signal);
    if (!current.signal.aborted) {
      detail.value = res.data;
    }
  } catch (err) {
    if (err instanceof SanviaApiError && err.kind === "aborted") return;
    errorState.value =
      err instanceof SanviaApiError
        ? err
        : new SanviaApiError({
            kind: "network",
            status: 0,
            message: "No se pudo cargar la ficha del documento normativo.",
          });
  } finally {
    if (controller === current) loading.value = false;
  }
}

onMounted(() => {
  void fetchDetail();
});

watch(resolvedId, () => {
  void fetchDetail();
});

onBeforeUnmount(() => {
  if (controller) controller.abort();
});
</script>

<template>
  <div class="space-y-6">
    <nav aria-label="Ruta de navegación">
      <RouterLink
        to="/normativa"
        class="inline-flex items-center gap-1 text-sm font-semibold text-link-default underline underline-offset-4 hover:text-link-hover"
      >
        ← Volver a la biblioteca normativa
      </RouterLink>
    </nav>

    <StatusBanner
      v-if="loading"
      variant="info"
      title="Cargando ficha documental..."
      message="Consultando metadatos y enlaces oficiales verificados."
    />

    <StatusBanner
      v-else-if="errorState"
      :variant="errorState.kind === 'service_disabled' || errorState.kind === 'rate_limited' ? 'warning' : 'error'"
      :title="
        errorState.kind === 'not_found'
          ? 'Documento no encontrado (HTTP 404)'
          : errorState.kind === 'service_disabled'
            ? 'Biblioteca documental temporalmente deshabilitada (HTTP 503)'
            : 'No se pudo cargar la ficha documental'
      "
      :message="errorState.message"
    />

    <article v-else-if="detail" class="space-y-6 rounded-xl border border-border-subtle bg-surface-base p-6">
      <StatusBanner
        v-if="detail.superseded_warning"
        variant="error"
        :title="detail.superseded_warning"
        message="Este documento se conserva únicamente para trazabilidad histórica y no debe utilizarse como norma vigente."
      />

      <header class="flex flex-wrap items-start justify-between gap-4 border-b border-border-subtle pb-4">
        <div class="space-y-1">
          <p class="text-xs font-semibold uppercase tracking-wide text-text-tertiary">
            {{ detail.document_type }} · {{ detail.norm_number }} · {{ detail.organization_name || detail.institution }}
          </p>
          <h1 class="text-2xl font-bold text-text-primary">{{ detail.title }}</h1>
        </div>
        <ValidityBadge :validity-status="detail.validity_status" />
      </header>

      <section aria-labelledby="doc-meta" class="space-y-3">
        <h2 id="doc-meta" class="text-lg font-bold text-text-primary">
          Metadatos oficiales y trazabilidad
        </h2>
        <dl class="grid grid-cols-1 gap-4 text-sm sm:grid-cols-3">
          <div>
            <dt class="text-xs font-semibold uppercase text-text-tertiary">Fecha de publicación</dt>
            <dd class="mt-0.5 text-text-primary">{{ formatIsoDate(detail.published_at) }}</dd>
          </div>
          <div>
            <dt class="text-xs font-semibold uppercase text-text-tertiary">Entrada en vigor</dt>
            <dd class="mt-0.5 text-text-primary">{{ formatIsoDate(detail.effective_from) }}</dd>
          </div>
          <div>
            <dt class="text-xs font-semibold uppercase text-text-tertiary">Última revisión humana</dt>
            <dd class="mt-0.5 text-text-primary">{{ formatIsoDate(detail.last_reviewed_at) }}</dd>
          </div>
        </dl>

        <p v-if="detail.version?.summary_plain_language" class="text-sm text-text-secondary">
          {{ detail.version.summary_plain_language }}
        </p>

        <div v-if="detail.superseded_by_document_id" class="pt-1">
          <RouterLink
            :to="{ name: 'document-detail', params: { id: String(detail.superseded_by_document_id) } }"
            class="text-sm font-semibold text-link-default underline underline-offset-4 hover:text-link-hover"
          >
            Consultar documento sucesor vigente →
          </RouterLink>
        </div>
      </section>

      <section
        v-if="detail.versions && detail.versions.length > 0"
        aria-labelledby="doc-versions"
        class="space-y-3 border-t border-border-subtle pt-4"
      >
        <h2 id="doc-versions" class="text-lg font-bold text-text-primary">
          Historial de versiones registradas
        </h2>
        <ul class="space-y-2 text-sm" role="list">
          <li
            v-for="(ver, idx) in detail.versions"
            :key="`${ver.version_label}-${idx}`"
            class="rounded-lg border border-border-subtle bg-surface-subtle px-3 py-2 text-xs text-text-secondary"
          >
            <strong class="text-text-primary">{{ ver.version_label }}</strong>
            · Captura: {{ formatIsoDate(ver.captured_at) }}
            · Método: {{ ver.extraction_method }}
          </li>
        </ul>
      </section>

      <section
        v-if="detail.relationships.outgoing.length > 0 || detail.relationships.incoming.length > 0"
        aria-labelledby="doc-relationships"
        class="space-y-3 border-t border-border-subtle pt-4"
      >
        <h2 id="doc-relationships" class="text-lg font-bold text-text-primary">
          Relaciones normativas documentadas
        </h2>
        <ul class="space-y-2 text-sm" role="list">
          <li
            v-for="(rel, idx) in detail.relationships.outgoing"
            :key="`out-${rel.document_id}-${idx}`"
            class="text-xs text-text-secondary"
          >
            <strong class="text-text-primary">{{ rel.relation_type }}</strong> →
            <RouterLink
              :to="{ name: 'document-detail', params: { id: String(rel.document_id) } }"
              class="font-semibold text-link-default underline underline-offset-4 hover:text-link-hover"
            >
              {{ rel.norm_number }} — {{ rel.title }}
            </RouterLink>
            <span v-if="rel.verified"> (verificada)</span>
          </li>
          <li
            v-for="(rel, idx) in detail.relationships.incoming"
            :key="`in-${rel.document_id}-${idx}`"
            class="text-xs text-text-secondary"
          >
            <RouterLink
              :to="{ name: 'document-detail', params: { id: String(rel.document_id) } }"
              class="font-semibold text-link-default underline underline-offset-4 hover:text-link-hover"
            >
              {{ rel.norm_number }} — {{ rel.title }}
            </RouterLink>
            → <strong class="text-text-primary">{{ rel.relation_type }}</strong> esta norma
            <span v-if="rel.verified"> (verificada)</span>
          </li>
        </ul>
      </section>

      <section
        v-if="detail.official_sources.length > 0"
        aria-labelledby="doc-sources"
        class="space-y-3 border-t border-border-subtle pt-4"
      >
        <h2 id="doc-sources" class="text-lg font-bold text-text-primary">
          Enlaces a fuentes oficiales
        </h2>
        <ul class="space-y-2 text-sm" role="list">
          <li v-for="(src, idx) in detail.official_sources" :key="idx">
            <a
              :href="src.official_url"
              target="_blank"
              rel="noopener noreferrer"
              class="font-semibold text-link-default underline underline-offset-4 hover:text-link-hover"
            >
              Ver documento en fuente oficial ↗
            </a>
            <span class="ml-2 text-xs text-text-tertiary">({{ src.redistribution_policy }})</span>
          </li>
        </ul>
      </section>

      <p v-if="detail.disclaimer" class="rounded-lg bg-status-warning-bg p-3 text-xs text-status-warning-text">
        {{ detail.disclaimer }}
      </p>
    </article>
  </div>
</template>
