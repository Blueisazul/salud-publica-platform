<script setup lang="ts">
import { onBeforeUnmount, onMounted, reactive, ref } from "vue";
import { RouterLink } from "vue-router";
import { defaultDocumentsApi, type DocumentsApiClient } from "../services/documentsApi";
import {
  ALLOWED_DOCUMENT_TYPES,
  ALLOWED_VALIDITY_STATUSES,
  type DocumentListItem,
  type DocumentSortOption,
  type DocumentType,
  type ValidityStatus,
} from "../types/documents";
import { SanviaApiError } from "../types/establishments";
import { formatIsoDate } from "../utils/confidence";
import StatusBanner from "../components/StatusBanner.vue";
import ValidityBadge from "../components/ValidityBadge.vue";

const props = withDefaults(
  defineProps<{
    apiClient?: DocumentsApiClient;
  }>(),
  {
    apiClient: () => defaultDocumentsApi,
  },
);

const form = reactive<{
  q: string;
  institution: string;
  subject: string;
  document_type: DocumentType | "";
  validity_status: ValidityStatus | "";
  include_superseded: boolean;
  sort: DocumentSortOption;
}>({
  q: "",
  institution: "",
  subject: "",
  document_type: "",
  validity_status: "",
  include_superseded: false,
  sort: "published_desc",
});

const items = ref<DocumentListItem[]>([]);
const meta = ref({ total: 0, page: 1, page_size: 20, total_pages: 0, include_superseded: false });
const loading = ref(false);
const errorState = ref<SanviaApiError | null>(null);
let controller: AbortController | null = null;

async function fetchDocuments(page = 1): Promise<void> {
  if (controller) controller.abort();
  const current = new AbortController();
  controller = current;

  loading.value = true;
  errorState.value = null;

  try {
    const res = await props.apiClient.listDocuments(
      {
        q: form.q.trim(),
        institution: form.institution.trim(),
        subject: form.subject.trim(),
        document_type: form.document_type,
        validity_status: form.validity_status,
        include_superseded: form.include_superseded,
        sort: form.sort,
        page,
        page_size: 20,
      },
      current.signal,
    );
    if (!current.signal.aborted) {
      items.value = res.data;
      meta.value = res.meta;
    }
  } catch (err) {
    if (err instanceof SanviaApiError && err.kind === "aborted") return;
    items.value = [];
    meta.value = { total: 0, page: 1, page_size: 20, total_pages: 0, include_superseded: false };
    errorState.value =
      err instanceof SanviaApiError
        ? err
        : new SanviaApiError({
            kind: "network",
            status: 0,
            message: "No se pudo consultar la biblioteca documental.",
          });
  } finally {
    if (controller === current) loading.value = false;
  }
}

function handleReset(): void {
  form.q = "";
  form.institution = "";
  form.subject = "";
  form.document_type = "";
  form.validity_status = "";
  form.include_superseded = false;
  form.sort = "published_desc";
  void fetchDocuments(1);
}

onMounted(() => {
  void fetchDocuments(1);
});

onBeforeUnmount(() => {
  if (controller) controller.abort();
});
</script>

<template>
  <div class="space-y-6">
    <section class="space-y-2">
      <h1 class="text-2xl font-bold text-text-primary sm:text-3xl">
        Biblioteca Documental y Normativa Sanitaria
      </h1>
      <p class="max-w-3xl text-sm text-text-secondary sm:text-base">
        Índice verificable de metadatos y enlaces a normas oficiales de salud pública del Perú. La existencia de un documento en el registro no implica por sí sola que esté vigente: verifica siempre su estado de vigencia y revisión humana.
      </p>
    </section>

    <form
      aria-label="Filtros de búsqueda de documentos normativos"
      class="rounded-xl border border-border-subtle bg-surface-subtle p-4"
      @submit.prevent="fetchDocuments(1)"
    >
      <div class="grid grid-cols-1 gap-4 md:grid-cols-2 lg:grid-cols-4">
        <div class="md:col-span-2">
          <label for="doc-q" class="block text-sm font-semibold text-text-primary">
            Buscar por título o número de norma
          </label>
          <input
            id="doc-q"
            v-model="form.q"
            type="search"
            maxlength="150"
            :disabled="loading"
            placeholder="Ej. RM 1176-2023-MINSA, vacunación"
            class="mt-1 block w-full rounded-lg border border-border-strong bg-surface-base px-3 py-2 text-sm text-text-primary"
          />
        </div>

        <div>
          <label for="doc-type" class="block text-sm font-semibold text-text-primary">
            Tipo documental
          </label>
          <select
            id="doc-type"
            v-model="form.document_type"
            :disabled="loading"
            class="mt-1 block w-full rounded-lg border border-border-strong bg-surface-base px-3 py-2 text-sm text-text-primary"
          >
            <option value="">Todos los tipos</option>
            <option v-for="t in ALLOWED_DOCUMENT_TYPES" :key="t" :value="t">
              {{ t }}
            </option>
          </select>
        </div>

        <div>
          <label for="doc-validity" class="block text-sm font-semibold text-text-primary">
            Estado de vigencia
          </label>
          <select
            id="doc-validity"
            v-model="form.validity_status"
            :disabled="loading"
            class="mt-1 block w-full rounded-lg border border-border-strong bg-surface-base px-3 py-2 text-sm text-text-primary"
          >
            <option value="">Todos los estados</option>
            <option v-for="v in ALLOWED_VALIDITY_STATUSES" :key="v" :value="v">
              {{ v }}
            </option>
          </select>
        </div>

        <div class="md:col-span-2">
          <label for="doc-institution" class="block text-sm font-semibold text-text-primary">
            Institución emisora
          </label>
          <input
            id="doc-institution"
            v-model="form.institution"
            type="text"
            maxlength="150"
            :disabled="loading"
            placeholder="Ej. MINSA, SUSALUD"
            class="mt-1 block w-full rounded-lg border border-border-strong bg-surface-base px-3 py-2 text-sm text-text-primary"
          />
        </div>

        <div class="md:col-span-2">
          <label for="doc-subject" class="block text-sm font-semibold text-text-primary">
            Materia o tema sanitario
          </label>
          <input
            id="doc-subject"
            v-model="form.subject"
            type="text"
            maxlength="80"
            :disabled="loading"
            placeholder="Ej. vacunacion, atencion_primaria"
            class="mt-1 block w-full rounded-lg border border-border-strong bg-surface-base px-3 py-2 text-sm text-text-primary"
          />
        </div>
      </div>

      <div class="mt-4 flex flex-wrap items-center justify-between gap-4 border-t border-border-subtle pt-4">
        <label class="inline-flex items-center gap-2 text-sm text-text-primary">
          <input
            id="doc-superseded"
            v-model="form.include_superseded"
            type="checkbox"
            :disabled="loading"
            class="h-4 w-4 rounded border-border-strong"
          />
          <span>Incluir documentos sustituidos históricos (no vigentes)</span>
        </label>

        <div class="flex items-center gap-2">
          <button
            type="button"
            :disabled="loading"
            class="rounded-lg border border-border-strong bg-surface-base px-4 py-2 text-sm font-semibold text-text-primary hover:bg-surface-muted disabled:opacity-50"
            @click="handleReset"
          >
            Limpiar
          </button>
          <button
            type="submit"
            :disabled="loading"
            class="rounded-lg bg-action-primary px-5 py-2 text-sm font-bold text-action-primary-text hover:bg-action-primary-hover disabled:opacity-50"
          >
            Buscar normas
          </button>
        </div>
      </div>
    </form>

    <StatusBanner
      v-if="loading"
      variant="info"
      title="Cargando documentos normativos..."
      message="Consultando el índice documental oficial."
    />

    <StatusBanner
      v-else-if="errorState"
      :variant="errorState.kind === 'service_disabled' || errorState.kind === 'rate_limited' ? 'warning' : 'error'"
      :title="
        errorState.kind === 'service_disabled'
          ? 'Biblioteca documental temporalmente deshabilitada (HTTP 503)'
          : errorState.kind === 'rate_limited'
            ? 'Límite temporal de consultas alcanzado (HTTP 429)'
            : 'Error al consultar la biblioteca documental'
      "
      :message="errorState.message"
      :field-errors="errorState.problem?.errors"
    />

    <StatusBanner
      v-else-if="items.length === 0"
      variant="unverified"
      title="No se encontraron documentos normativos"
      message="No existen documentos aprobados que coincidan con los criterios seleccionados."
    />

    <section v-else aria-label="Listado de documentos normativos" class="space-y-4">
      <p role="status" aria-live="polite" class="text-sm text-text-secondary">
        Mostrando <strong>{{ items.length }}</strong> de <strong>{{ meta.total }}</strong> documentos.
      </p>

      <ul class="space-y-3" role="list">
        <li
          v-for="doc in items"
          :key="doc.id"
          class="rounded-xl border border-border-subtle bg-surface-base p-4"
        >
          <div
            v-if="doc.superseded_warning"
            role="alert"
            class="mb-3 rounded-md border border-status-error-border bg-status-error-bg px-3 py-1.5 text-xs font-bold text-status-error-text"
          >
            {{ doc.superseded_warning }}
          </div>

          <div class="flex flex-wrap items-start justify-between gap-3">
            <div class="space-y-1">
              <p class="text-xs font-semibold uppercase text-text-tertiary">
                {{ doc.document_type }} · {{ doc.norm_number }} · {{ doc.institution }}
              </p>
              <h2 class="text-base font-bold text-text-primary">
                <RouterLink
                  :to="{ name: 'document-detail', params: { id: String(doc.id) } }"
                  class="text-link-default underline underline-offset-4 hover:text-link-hover"
                >
                  {{ doc.title }}
                </RouterLink>
              </h2>
            </div>

            <ValidityBadge :validity-status="doc.validity_status" />
          </div>

          <div class="mt-3 flex flex-wrap items-center justify-between gap-2 border-t border-border-subtle pt-3 text-xs text-text-tertiary">
            <span>
              Publicación: {{ formatIsoDate(doc.published_at) }}
              · Última revisión: {{ formatIsoDate(doc.last_reviewed_at) }}
            </span>
            <div class="flex items-center gap-4">
              <a
                v-if="doc.official_url"
                :href="doc.official_url"
                target="_blank"
                rel="noopener noreferrer"
                class="font-semibold text-link-default underline underline-offset-4 hover:text-link-hover"
              >
                Ver fuente oficial ↗
              </a>
              <RouterLink
                :to="{ name: 'document-detail', params: { id: String(doc.id) } }"
                class="font-semibold text-link-default underline underline-offset-4 hover:text-link-hover"
              >
                Ver ficha
              </RouterLink>
            </div>
          </div>
        </li>
      </ul>
    </section>
  </div>
</template>
