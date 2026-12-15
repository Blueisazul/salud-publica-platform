<script setup lang="ts">
import { RouterLink } from "vue-router";
</script>

<template>
  <a href="#contenido-principal" class="skip-link">
    Saltar al contenido principal
  </a>

  <header class="border-b border-border-subtle bg-surface-base">
    <div class="bg-brand-primary text-action-primary-text">
      <div class="mx-auto flex max-w-6xl flex-wrap items-center justify-between gap-2 px-4 py-2 text-sm font-medium">
        <p>
          <strong>SANVIA</strong> — Plataforma cívica independiente de consulta informativa sobre salud pública del Perú.
        </p>
        <p>
          Emergencias u orientación oficial: <strong>Línea 113 Salud</strong> (gratuita).
        </p>
      </div>
    </div>

    <div class="mx-auto flex max-w-6xl flex-wrap items-center justify-between gap-4 px-4 py-4">
      <div class="flex items-center gap-3">
        <RouterLink
          to="/"
          class="inline-flex items-center gap-2 rounded-md text-xl font-bold text-text-primary no-underline hover:text-link-hover"
        >
          <span
            aria-hidden="true"
            class="inline-flex h-8 w-8 items-center justify-center rounded-md bg-brand-primary text-sm font-extrabold text-action-primary-text"
          >
            S
          </span>
          <span>SANVIA</span>
        </RouterLink>
        <span class="hidden text-sm text-text-secondary sm:inline">
          Directorio de Establecimientos de Salud (IPRESS)
        </span>
      </div>

      <nav aria-label="Navegación principal" class="flex items-center gap-4 text-sm font-medium">
        <RouterLink
          to="/"
          class="text-link-default underline underline-offset-4 hover:text-link-hover"
        >
          Directorio
        </RouterLink>
        <RouterLink
          to="/normativa"
          class="text-link-default underline underline-offset-4 hover:text-link-hover"
        >
          Biblioteca normativa
        </RouterLink>
      </nav>
    </div>

    <div
      role="note"
      aria-label="Aviso no clínico"
      class="border-t border-status-warning-border/40 bg-status-warning-bg text-status-warning-text"
    >
      <div class="mx-auto max-w-6xl px-4 py-2 text-xs sm:text-sm">
        <strong>Aviso informativo:</strong> SANVIA no representa al MINSA ni a SUSALUD, no brinda diagnóstico ni triaje clínico y no garantiza disponibilidad en tiempo real de citas, horarios o vacunas.
      </div>
    </div>
  </header>
</template>
