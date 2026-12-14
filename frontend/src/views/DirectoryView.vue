<script setup lang="ts">
import { computed, defineAsyncComponent, onBeforeUnmount, onMounted, ref } from "vue";
import {
  defaultEstablishmentsApi,
  type EstablishmentsApiClient,
} from "../services/establishmentsApi";
import {
  type EstablishmentListItem,
  type EstablishmentLocationsResponse,
  type EstablishmentSearchFilters,
  type PaginationMeta,
  SanviaApiError,
} from "../types/establishments";
import EstablishmentList from "../components/EstablishmentList.vue";
import SearchFilters from "../components/SearchFilters.vue";
import StatusBanner from "../components/StatusBanner.vue";

const EstablishmentMap = defineAsyncComponent(
  () => import("../components/EstablishmentMap.vue"),
);

const props = withDefaults(
  defineProps<{
    apiClient?: EstablishmentsApiClient;
    pmtilesUrlOverride?: string | null;
    webGlOverride?: boolean;
  }>(),
  {
    apiClient: () => defaultEstablishmentsApi,
    pmtilesUrlOverride: undefined,
    webGlOverride: undefined,
  },
);

const filters = ref<EstablishmentSearchFilters>({
  q: "",
  department_code: "",
  province_code: "",
  ubigeo: "",
  sector: "",
  organization: "",
  category: "",
  mappable_only: false,
  sort: "name_asc",
  page: 1,
  page_size: 20,
});

const items = ref<EstablishmentListItem[]>([]);
const meta = ref<PaginationMeta>({ total: 0, page: 1, page_size: 20, total_pages: 0 });
const locations = ref<EstablishmentLocationsResponse | null>(null);
const selectedCodIpress = ref<string | null>(null);
const activeView = ref<"list" | "map">("list");

const loading = ref(false);
const errorState = ref<SanviaApiError | null>(null);

let activeController: AbortController | null = null;

const bannerInfo = computed(() => {
  const err = errorState.value;
  if (!err) return null;

  switch (err.kind) {
    case "service_disabled":
      return {
        variant: "warning" as const,
        title: "Catálogo público temporalmente deshabilitado (HTTP 503)",
        message: err.message,
        fieldErrors: err.problem?.errors,
      };
    case "rate_limited":
      return {
        variant: "warning" as const,
        title: "Límite temporal de consultas alcanzado (HTTP 429)",
        message: err.message,
        fieldErrors: err.problem?.errors,
      };
    case "validation":
      return {
        variant: "error" as const,
        title: "Filtros de búsqueda inválidos (HTTP 400)",
        message: err.message,
        fieldErrors: err.problem?.errors,
      };
    case "network":
      return {
        variant: "error" as const,
        title: "No se pudo conectar con el servicio",
        message: err.message,
        fieldErrors: undefined,
      };
    default:
      return {
        variant: "error" as const,
        title: "Error al consultar el directorio",
        message: err.message,
        fieldErrors: err.problem?.errors,
      };
  }
});

async function fetchDirectory(): Promise<void> {
  if (activeController) {
    activeController.abort();
  }
  const controller = new AbortController();
  activeController = controller;

  loading.value = true;
  errorState.value = null;

  try {
    const listRes = await props.apiClient.listEstablishments(filters.value, controller.signal);
    if (controller.signal.aborted) return;

    items.value = listRes.data;
    meta.value = listRes.meta;

    // Consulta paralela ligera de ubicaciones mapeables solo si el listado respondio 200
    try {
      const locRes = await props.apiClient.listLocations(
        {
          q: filters.value.q,
          ubigeo: filters.value.ubigeo,
          sector: filters.value.sector,
          category: filters.value.category,
          limit: 500,
        },
        controller.signal,
      );
      if (!controller.signal.aborted) {
        locations.value = locRes;
      }
    } catch (locErr) {
      if (!(locErr instanceof SanviaApiError && locErr.kind === "aborted")) {
        locations.value = null;
      }
    }
  } catch (err) {
    if (err instanceof SanviaApiError && err.kind === "aborted") {
      return;
    }
    items.value = [];
    meta.value = { total: 0, page: 1, page_size: filters.value.page_size ?? 20, total_pages: 0 };
    locations.value = null;
    errorState.value =
      err instanceof SanviaApiError
        ? err
        : new SanviaApiError({
            kind: "network",
            status: 0,
            message: "No fue posible obtener los resultados del directorio.",
          });
  } finally {
    if (activeController === controller) {
      loading.value = false;
    }
  }
}

function handleSearch(nextFilters: EstablishmentSearchFilters): void {
  filters.value = { ...nextFilters, page: 1 };
  selectedCodIpress.value = null;
  void fetchDirectory();
}

function handleReset(): void {
  filters.value = {
    q: "",
    department_code: "",
    province_code: "",
    ubigeo: "",
    sector: "",
    organization: "",
    category: "",
    mappable_only: false,
    sort: "name_asc",
    page: 1,
    page_size: 20,
  };
  selectedCodIpress.value = null;
  void fetchDirectory();
}

function handlePageChange(page: number): void {
  filters.value = { ...filters.value, page };
  void fetchDirectory();
}

function handleSelect(codIpress: string): void {
  selectedCodIpress.value = codIpress;
}

onMounted(() => {
  void fetchDirectory();
});

onBeforeUnmount(() => {
  if (activeController) {
    activeController.abort();
  }
});
</script>

<template>
  <div class="space-y-6">
    <section class="space-y-2">
      <h1 class="text-2xl font-bold text-text-primary sm:text-3xl">
        Directorio de Establecimientos de Salud del Perú
      </h1>
      <p class="max-w-3xl text-sm text-text-secondary sm:text-base">
        Consulta establecimientos activos registrados en RENIPRESS (SUSALUD) por nombre, código IPRESS, territorio, sector o categoría. Las ubicaciones sin corroboración territorial se mantienen disponibles en la lista y nunca se presentan como pines verificados.
      </p>
    </section>

    <SearchFilters
      :model-value="filters"
      :disabled="loading"
      @submit="handleSearch"
      @reset="handleReset"
    />

    <div
      role="tablist"
      aria-label="Modo de visualización del directorio"
      class="inline-flex rounded-lg border border-border-subtle bg-surface-muted p-1"
    >
      <button
        id="tab-list"
        type="button"
        role="tab"
        :aria-selected="activeView === 'list'"
        aria-controls="panel-list"
        class="rounded-md px-4 py-1.5 text-sm font-semibold"
        :class="
          activeView === 'list'
            ? 'bg-action-primary text-action-primary-text shadow-xs'
            : 'text-text-secondary hover:text-text-primary'
        "
        @click="activeView = 'list'"
      >
        Vista de lista accesible
      </button>
      <button
        id="tab-map"
        type="button"
        role="tab"
        :aria-selected="activeView === 'map'"
        aria-controls="panel-map"
        class="rounded-md px-4 py-1.5 text-sm font-semibold"
        :class="
          activeView === 'map'
            ? 'bg-action-primary text-action-primary-text shadow-xs'
            : 'text-text-secondary hover:text-text-primary'
        "
        @click="activeView = 'map'"
      >
        Vista de mapa
      </button>
    </div>

    <StatusBanner
      v-if="loading"
      variant="info"
      title="Cargando establecimientos..."
      message="Consultando el directorio oficial de establecimientos de salud."
    />

    <StatusBanner
      v-else-if="bannerInfo"
      :variant="bannerInfo.variant"
      :title="bannerInfo.title"
      :message="bannerInfo.message"
      :field-errors="bannerInfo.fieldErrors"
    />

    <template v-else>
      <div v-if="activeView === 'list'" id="panel-list" role="tabpanel" aria-labelledby="tab-list">
        <StatusBanner
          v-if="items.length === 0"
          variant="unverified"
          title="No se encontraron establecimientos"
          message="No existen establecimientos activos que coincidan con los filtros seleccionados. Prueba limpiando o ajustando los criterios de búsqueda."
        />
        <EstablishmentList
          v-else
          :items="items"
          :meta="meta"
          :selected-cod-ipress="selectedCodIpress"
          @select="handleSelect"
          @change-page="handlePageChange"
        />
      </div>

      <div v-else id="panel-map" role="tabpanel" aria-labelledby="tab-map">
        <EstablishmentMap
          :locations="locations"
          :selected-cod-ipress="selectedCodIpress"
          :pmtiles-url-override="pmtilesUrlOverride"
          :web-gl-override="webGlOverride"
          @select="handleSelect"
          @switch-to-list="activeView = 'list'"
        />
      </div>
    </template>
  </div>
</template>
