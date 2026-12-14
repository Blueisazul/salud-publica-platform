<script setup lang="ts">
defineProps<{
  showOsmAttribution?: boolean;
}>();
</script>

<template>
  <footer class="mt-12 border-t border-border-subtle bg-surface-subtle text-text-secondary">
    <div class="mx-auto max-w-6xl space-y-3 px-4 py-6 text-xs sm:text-sm">
      <p class="font-semibold text-text-primary">
        SANVIA — Plataforma independiente y abierta (código bajo Apache-2.0)
      </p>
      <p>
        Fuente del directorio: Registro Nacional de Instituciones Prestadoras de Servicios de Salud (RENIPRESS — SUSALUD vía Plataforma Nacional de Datos Abiertos, licencia ODC-By 1.0). Límites distritales referenciales: IGN vía PNDA (escala 1:100 000, licencia ODC-By 1.0).
      </p>
      <p v-if="showOsmAttribution">
        Cartografía base: © OpenStreetMap contributors (licencia ODbL 1.0), servida mediante archivo estático PMTiles independiente del padrón RENIPRESS.
      </p>
      <p class="text-text-tertiary">
        Sin cuentas ciudadanas, sin cookies de seguimiento y sin almacenamiento de datos personales. Ante emergencias médicas, comunícate con la Línea 113 Salud o acude al establecimiento oficial más cercano.
      </p>
    </div>
  </footer>
</template>
