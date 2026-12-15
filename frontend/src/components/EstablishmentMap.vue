<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref, watch } from "vue";
import maplibregl, { type GeoJSONSource, type Map as MapLibreMap } from "maplibre-gl";
import "maplibre-gl/dist/maplibre-gl.css";
import type { EstablishmentLocationsResponse } from "../types/establishments";
import {
  buildPmtilesStyle,
  ensurePmtilesProtocolRegistered,
  type MapAvailabilityStatus,
  RENIPRESS_ODCBY_ATTRIBUTION,
  resolveMapAvailability,
} from "../services/pmtilesAdapter";
import StatusBanner from "./StatusBanner.vue";

const props = defineProps<{
  locations: EstablishmentLocationsResponse | null;
  selectedCodIpress: string | null;
  pmtilesUrlOverride?: string | null;
  webGlOverride?: boolean;
}>();

const emit = defineEmits<{
  (e: "select", codIpress: string): void;
  (e: "switch-to-list"): void;
}>();

const mapContainer = ref<HTMLElement | null>(null);
let mapInstance: MapLibreMap | null = null;
const mapInitError = ref<string | null>(null);

const availability = computed<MapAvailabilityStatus>(() =>
  resolveMapAvailability({
    pmtilesUrl: props.pmtilesUrlOverride,
    webGlSupported: props.webGlOverride,
  }),
);

const mappableCount = computed(() => props.locations?.meta.mapped_count ?? 0);
const unmappedCount = computed(() => props.locations?.meta.unmapped_matching_count ?? 0);

const SOURCE_ID = "sanvia-establishments";
const LAYER_ID = "sanvia-establishments-points";

function syncGeoJsonSource(): void {
  if (!mapInstance || !props.locations) return;
  const source = mapInstance.getSource(SOURCE_ID) as GeoJSONSource | undefined;
  if (source) {
    source.setData({
      type: "FeatureCollection",
      features: props.locations.features,
    });
  }
}

function mountMap(): void {
  if (!availability.value.ready || !mapContainer.value) return;
  try {
    ensurePmtilesProtocolRegistered();
    mapInstance = new maplibregl.Map({
      container: mapContainer.value,
      style: buildPmtilesStyle(availability.value.pmtilesUrl),
      center: [-75.0152, -9.19], // Centro geográfico aproximado del Perú (EPSG:4326)
      zoom: 4.6,
      attributionControl: { compact: false },
    });

    mapInstance.addControl(new maplibregl.NavigationControl({ showCompass: false }), "top-right");

    mapInstance.on("error", () => {
      mapInitError.value =
        "No fue posible cargar la capa cartográfica PMTiles en este entorno. Utiliza la vista de lista accesible.";
    });

    mapInstance.on("load", () => {
      if (!mapInstance) return;
      mapInstance.addSource(SOURCE_ID, {
        type: "geojson",
        data: {
          type: "FeatureCollection",
          features: props.locations?.features ?? [],
        },
      });
      mapInstance.addLayer({
        id: LAYER_ID,
        type: "circle",
        source: SOURCE_ID,
        paint: {
          "circle-radius": 6,
          "circle-color": "#0e6b82",
          "circle-stroke-width": 2,
          "circle-stroke-color": "#ffffff",
        },
      });

      mapInstance.on("click", LAYER_ID, (event) => {
        const feat = event.features?.[0];
        const cod = feat?.properties?.cod_ipress;
        if (typeof cod === "string" && cod) {
          emit("select", cod);
        }
      });
    });
  } catch {
    mapInitError.value =
      "No fue posible inicializar el lienzo cartográfico en este navegador. Utiliza la vista de lista accesible.";
  }
}

onMounted(() => {
  mountMap();
});

watch(
  () => props.locations,
  () => {
    syncGeoJsonSource();
  },
);

onBeforeUnmount(() => {
  if (mapInstance) {
    mapInstance.remove();
    mapInstance = null;
  }
});
</script>

<template>
  <section aria-label="Mapa interactivo de establecimientos mapeables" class="space-y-3">
    <div
      class="flex flex-wrap items-center justify-between gap-2 rounded-lg border border-border-subtle bg-surface-subtle px-3 py-2 text-xs text-text-secondary"
    >
      <p role="status" aria-live="polite">
        <strong>{{ mappableCount }}</strong> establecimientos con ubicación mapeable en EPSG:4326.
        <span v-if="unmappedCount > 0">
          <strong>{{ unmappedCount }}</strong> establecimientos adicionales sin ubicación mapeable disponibles en la vista de lista.
        </span>
      </p>
      <span class="text-text-tertiary">{{ RENIPRESS_ODCBY_ATTRIBUTION }}</span>
    </div>

    <div v-if="!availability.ready || mapInitError" class="space-y-3">
      <StatusBanner
        variant="info"
        :title="
          availability.reason === 'webgl_unavailable'
            ? 'Mapa no disponible sin WebGL'
            : 'Capa cartográfica PMTiles no configurada'
        "
        :message="mapInitError || (!availability.ready ? availability.message : '')"
      />
      <div class="rounded-xl border border-dashed border-border-strong bg-surface-muted p-6 text-center text-sm text-text-secondary">
        <p class="font-semibold text-text-primary">
          Vista de lista accesible disponible en todo momento
        </p>
        <p class="mt-1">
          SANVIA no utiliza servidores externos de teselas no autorizados ni muestra ubicaciones no corroboradas como pines verificados.
        </p>
        <button
          type="button"
          class="mt-4 rounded-lg bg-action-primary px-4 py-2 text-sm font-bold text-action-primary-text hover:bg-action-primary-hover"
          @click="emit('switch-to-list')"
        >
          Ir a la vista de lista
        </button>
      </div>
    </div>

    <div v-else class="overflow-hidden rounded-xl border border-border-subtle">
      <div
        ref="mapContainer"
        role="region"
        aria-label="Mapa de establecimientos de salud verificados en el Perú"
        class="h-96 w-full bg-surface-muted"
      />
      <p class="border-t border-border-subtle bg-surface-subtle px-3 py-1.5 text-xs text-text-tertiary">
        Atribución cartográfica: {{ availability.attribution }}
      </p>
    </div>
  </section>
</template>
