<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref, watch } from "vue";
import { RouterLink, useRoute } from "vue-router";
import {
  defaultEstablishmentsApi,
  type EstablishmentsApiClient,
} from "../services/establishmentsApi";
import { type EstablishmentDetail, SanviaApiError } from "../types/establishments";
import { formatIsoDate, formatSectorLabel } from "../utils/confidence";
import ConfidenceBadge from "../components/ConfidenceBadge.vue";
import StatusBanner from "../components/StatusBanner.vue";

const props = withDefaults(
  defineProps<{
    codIpress?: string;
    apiClient?: EstablishmentsApiClient;
  }>(),
  {
    codIpress: undefined,
    apiClient: () => defaultEstablishmentsApi,
  },
);

const route = useRoute();
const resolvedCodIpress = computed(
  () => props.codIpress ?? String(route.params.codIpress ?? ""),
);

const detail = ref<EstablishmentDetail | null>(null);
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
    const res = await props.apiClient.getEstablishmentDetail(
      resolvedCodIpress.value,
      current.signal,
    );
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
            message: "No fue posible cargar la ficha del establecimiento.",
          });
  } finally {
    if (controller === current) {
      loading.value = false;
    }
  }
}

onMounted(() => {
  void fetchDetail();
});

watch(resolvedCodIpress, () => {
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
        to="/"
        class="inline-flex items-center gap-1 text-sm font-semibold text-link-default underline underline-offset-4 hover:text-link-hover"
      >
        ← Volver al directorio de establecimientos
      </RouterLink>
    </nav>

    <StatusBanner
      v-if="loading"
      variant="info"
      title="Cargando ficha del establecimiento..."
      message="Consultando los datos oficiales trazables del establecimiento."
    />

    <StatusBanner
      v-else-if="errorState"
      :variant="errorState.kind === 'service_disabled' || errorState.kind === 'rate_limited' ? 'warning' : 'error'"
      :title="
        errorState.kind === 'not_found'
          ? 'Establecimiento no encontrado (HTTP 404)'
          : errorState.kind === 'validation'
            ? 'Código IPRESS inválido (HTTP 400)'
            : errorState.kind === 'service_disabled'
              ? 'Catálogo público temporalmente deshabilitado (HTTP 503)'
              : errorState.kind === 'rate_limited'
                ? 'Límite temporal de consultas alcanzado (HTTP 429)'
                : 'No se pudo cargar la ficha'
      "
      :message="errorState.message"
      :field-errors="errorState.problem?.errors"
    />

    <article v-else-if="detail" class="space-y-6 rounded-xl border border-border-subtle bg-surface-base p-6">
      <header class="flex flex-wrap items-start justify-between gap-4 border-b border-border-subtle pb-4">
        <div class="space-y-1">
          <p class="text-xs font-semibold uppercase tracking-wide text-text-tertiary">
            Código IPRESS {{ detail.cod_ipress }} · Estado {{ detail.status }}
          </p>
          <h1 class="text-2xl font-bold text-text-primary">{{ detail.name }}</h1>
          <p class="text-sm text-text-secondary">
            {{ detail.organization_name || detail.institution }}
            <span v-if="detail.sector"> ({{ formatSectorLabel(detail.sector) }})</span>
            <span v-if="detail.category"> · Categoría {{ detail.category }}</span>
          </p>
        </div>

        <ConfidenceBadge
          :confidence-state="detail.location.confidence_state"
          :is-mappable="detail.location.is_mappable"
        />
      </header>

      <section aria-labelledby="sec-identificacion" class="space-y-3">
        <h2 id="sec-identificacion" class="text-lg font-bold text-text-primary">
          Identificación y ubicación administrativa
        </h2>
        <dl class="grid grid-cols-1 gap-4 text-sm sm:grid-cols-2 lg:grid-cols-3">
          <div>
            <dt class="text-xs font-semibold uppercase text-text-tertiary">Dirección</dt>
            <dd class="mt-0.5 text-text-primary">
              {{ detail.address || "No registrada en el corte oficial" }}
            </dd>
          </div>
          <div>
            <dt class="text-xs font-semibold uppercase text-text-tertiary">Distrito / Provincia / Departamento</dt>
            <dd class="mt-0.5 text-text-primary">
              {{ [detail.district, detail.province, detail.department].filter(Boolean).join(" / ") || "No disponible" }}
            </dd>
          </div>
          <div>
            <dt class="text-xs font-semibold uppercase text-text-tertiary">UBIGEO</dt>
            <dd class="mt-0.5 text-text-primary">{{ detail.ubigeo || "No disponible" }}</dd>
          </div>
          <div v-if="detail.classification">
            <dt class="text-xs font-semibold uppercase text-text-tertiary">Clasificación</dt>
            <dd class="mt-0.5 text-text-primary">{{ detail.classification }}</dd>
          </div>
          <div v-if="detail.facility_type">
            <dt class="text-xs font-semibold uppercase text-text-tertiary">Tipo de establecimiento</dt>
            <dd class="mt-0.5 text-text-primary">{{ detail.facility_type }}</dd>
          </div>
          <div v-if="detail.disa || detail.red || detail.microred">
            <dt class="text-xs font-semibold uppercase text-text-tertiary">DISA / Red / Microrred</dt>
            <dd class="mt-0.5 text-text-primary">
              {{ [detail.disa, detail.red, detail.microred].filter(Boolean).join(" · ") }}
            </dd>
          </div>
        </dl>
      </section>

      <section aria-labelledby="sec-geografia" class="space-y-3 border-t border-border-subtle pt-4">
        <h2 id="sec-geografia" class="text-lg font-bold text-text-primary">
          Estado de ubicación geográfica
        </h2>
        <div v-if="detail.location.is_mappable && detail.location.lat !== null && detail.location.lon !== null">
          <p class="text-sm text-text-secondary">
            Coordenadas verificadas (EPSG:4326):
            <strong class="text-text-primary">
              Lat {{ detail.location.lat.toFixed(6) }}, Lon {{ detail.location.lon.toFixed(6) }}
            </strong>
            (precisión: {{ detail.location.precision_level }}).
          </p>
        </div>
        <StatusBanner
          v-else
          variant="unverified"
          title="Ubicación no mapeable en mapa"
          :message="
            detail.location.warning_message ||
              'Este establecimiento está activo en RENIPRESS, pero sus coordenadas oficiales no están disponibles o no superaron la validación territorial. Verifica la dirección antes de desplazarte.'
          "
        />
      </section>

      <section aria-labelledby="sec-contacto" class="space-y-3 border-t border-border-subtle pt-4">
        <h2 id="sec-contacto" class="text-lg font-bold text-text-primary">
          Contacto y horario reportados
        </h2>
        <dl class="grid grid-cols-1 gap-4 text-sm sm:grid-cols-2">
          <div>
            <dt class="text-xs font-semibold uppercase text-text-tertiary">Teléfono</dt>
            <dd class="mt-0.5 text-text-primary">
              {{ detail.phone || "No disponible en el registro oficial" }}
            </dd>
            <p v-if="detail.phone_warning" class="mt-1 text-xs text-status-warning-text">
              {{ detail.phone_warning }}
            </p>
          </div>
          <div>
            <dt class="text-xs font-semibold uppercase text-text-tertiary">Horario reportado</dt>
            <dd class="mt-0.5 text-text-primary">
              {{ detail.schedule_text || "No disponible en el registro oficial" }}
            </dd>
            <p v-if="detail.schedule_warning" class="mt-1 text-xs text-status-warning-text">
              {{ detail.schedule_warning }}
            </p>
          </div>
        </dl>
      </section>

      <section aria-labelledby="sec-procedencia" class="space-y-3 border-t border-border-subtle pt-4">
        <h2 id="sec-procedencia" class="text-lg font-bold text-text-primary">
          Procedencia, trazabilidad y limitaciones
        </h2>
        <p class="text-sm text-text-secondary">
          {{ detail.provenance.attribution_text || detail.provenance.source_name }}
        </p>
        <dl class="grid grid-cols-1 gap-3 text-xs text-text-secondary sm:grid-cols-3">
          <div>
            <dt class="font-semibold uppercase text-text-tertiary">Fecha de corte</dt>
            <dd>{{ formatIsoDate(detail.provenance.source_snapshot_date) }}</dd>
          </div>
          <div>
            <dt class="font-semibold uppercase text-text-tertiary">Última verificación</dt>
            <dd>{{ formatIsoDate(detail.provenance.last_verified_at) }}</dd>
          </div>
          <div>
            <dt class="font-semibold uppercase text-text-tertiary">Licencia</dt>
            <dd>{{ detail.provenance.license || "ODC-By 1.0" }}</dd>
          </div>
        </dl>

        <ul
          v-if="detail.provenance.known_limitations.length > 0"
          class="list-disc space-y-1 pl-5 text-xs text-text-secondary"
        >
          <li v-for="(lim, idx) in detail.provenance.known_limitations" :key="idx">
            {{ lim }}
          </li>
        </ul>

        <p v-if="detail.disclaimer" class="rounded-lg bg-status-warning-bg p-3 text-xs text-status-warning-text">
          {{ detail.disclaimer }}
        </p>
      </section>
    </article>
  </div>
</template>
