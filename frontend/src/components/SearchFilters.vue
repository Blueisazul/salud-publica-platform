<script setup lang="ts">
import { reactive, watch } from "vue";
import {
  ALLOWED_CATEGORIES,
  ALLOWED_SECTORS,
  type CategoryCode,
  type EstablishmentSearchFilters,
  type SectorType,
  type SortOption,
} from "../types/establishments";
import { formatSectorLabel } from "../utils/confidence";

const props = defineProps<{
  modelValue: EstablishmentSearchFilters;
  disabled?: boolean;
}>();

const emit = defineEmits<{
  (e: "submit", filters: EstablishmentSearchFilters): void;
  (e: "reset"): void;
}>();

const form = reactive<{
  q: string;
  department_code: string;
  province_code: string;
  ubigeo: string;
  sector: SectorType | "";
  organization: string;
  category: CategoryCode | "";
  mappable_only: boolean;
  sort: SortOption;
}>({
  q: props.modelValue.q ?? "",
  department_code: props.modelValue.department_code ?? "",
  province_code: props.modelValue.province_code ?? "",
  ubigeo: props.modelValue.ubigeo ?? "",
  sector: props.modelValue.sector ?? "",
  organization: props.modelValue.organization ?? "",
  category: props.modelValue.category ?? "",
  mappable_only: Boolean(props.modelValue.mappable_only),
  sort: props.modelValue.sort ?? "name_asc",
});

watch(
  () => props.modelValue,
  (val) => {
    form.q = val.q ?? "";
    form.department_code = val.department_code ?? "";
    form.province_code = val.province_code ?? "";
    form.ubigeo = val.ubigeo ?? "";
    form.sector = val.sector ?? "";
    form.organization = val.organization ?? "";
    form.category = val.category ?? "";
    form.mappable_only = Boolean(val.mappable_only);
    form.sort = val.sort ?? "name_asc";
  },
  { deep: true },
);

function handleSubmit(): void {
  emit("submit", {
    q: form.q.trim(),
    department_code: form.department_code.trim(),
    province_code: form.province_code.trim(),
    ubigeo: form.ubigeo.trim(),
    sector: form.sector,
    organization: form.organization.trim(),
    category: form.category,
    mappable_only: form.mappable_only,
    sort: form.sort,
    page: 1,
    page_size: props.modelValue.page_size ?? 20,
  });
}

function handleReset(): void {
  form.q = "";
  form.department_code = "";
  form.province_code = "";
  form.ubigeo = "";
  form.sector = "";
  form.organization = "";
  form.category = "";
  form.mappable_only = false;
  form.sort = "name_asc";
  emit("reset");
}
</script>

<template>
  <form
    aria-label="Filtros de búsqueda de establecimientos"
    class="rounded-xl border border-border-subtle bg-surface-subtle p-4 shadow-xs"
    @submit.prevent="handleSubmit"
  >
    <div class="grid grid-cols-1 gap-4 md:grid-cols-2 lg:grid-cols-4">
      <div class="md:col-span-2">
        <label for="filter-q" class="block text-sm font-semibold text-text-primary">
          Buscar por nombre, dirección o código IPRESS
        </label>
        <input
          id="filter-q"
          v-model="form.q"
          type="search"
          maxlength="120"
          :disabled="disabled"
          placeholder="Ej. Hospital, Posta, 00001234"
          class="mt-1 block w-full rounded-lg border border-border-strong bg-surface-base px-3 py-2 text-sm text-text-primary"
        />
      </div>

      <div>
        <label for="filter-sector" class="block text-sm font-semibold text-text-primary">
          Sector
        </label>
        <select
          id="filter-sector"
          v-model="form.sector"
          :disabled="disabled"
          class="mt-1 block w-full rounded-lg border border-border-strong bg-surface-base px-3 py-2 text-sm text-text-primary"
        >
          <option value="">Todos los sectores</option>
          <option v-for="sec in ALLOWED_SECTORS" :key="sec" :value="sec">
            {{ formatSectorLabel(sec) }}
          </option>
        </select>
      </div>

      <div>
        <label for="filter-category" class="block text-sm font-semibold text-text-primary">
          Categoría RENIPRESS
        </label>
        <select
          id="filter-category"
          v-model="form.category"
          :disabled="disabled"
          class="mt-1 block w-full rounded-lg border border-border-strong bg-surface-base px-3 py-2 text-sm text-text-primary"
        >
          <option value="">Todas las categorías</option>
          <option v-for="cat in ALLOWED_CATEGORIES" :key="cat" :value="cat">
            {{ cat === "SIN_CATEGORIA" ? "Sin categoría" : cat }}
          </option>
        </select>
      </div>

      <div>
        <label for="filter-department" class="block text-sm font-semibold text-text-primary">
          Código departamento (2 dígitos)
        </label>
        <input
          id="filter-department"
          v-model="form.department_code"
          type="text"
          inputmode="numeric"
          maxlength="2"
          :disabled="disabled"
          placeholder="Ej. 15"
          class="mt-1 block w-full rounded-lg border border-border-strong bg-surface-base px-3 py-2 text-sm text-text-primary"
        />
      </div>

      <div>
        <label for="filter-province" class="block text-sm font-semibold text-text-primary">
          Código provincia (4 dígitos)
        </label>
        <input
          id="filter-province"
          v-model="form.province_code"
          type="text"
          inputmode="numeric"
          maxlength="4"
          :disabled="disabled"
          placeholder="Ej. 1501"
          class="mt-1 block w-full rounded-lg border border-border-strong bg-surface-base px-3 py-2 text-sm text-text-primary"
        />
      </div>

      <div>
        <label for="filter-ubigeo" class="block text-sm font-semibold text-text-primary">
          UBIGEO distrito (6 dígitos)
        </label>
        <input
          id="filter-ubigeo"
          v-model="form.ubigeo"
          type="text"
          inputmode="numeric"
          maxlength="6"
          :disabled="disabled"
          placeholder="Ej. 150101"
          class="mt-1 block w-full rounded-lg border border-border-strong bg-surface-base px-3 py-2 text-sm text-text-primary"
        />
      </div>

      <div>
        <label for="filter-organization" class="block text-sm font-semibold text-text-primary">
          Institución / organización
        </label>
        <input
          id="filter-organization"
          v-model="form.organization"
          type="text"
          maxlength="120"
          :disabled="disabled"
          placeholder="Ej. MINSA, ESSALUD"
          class="mt-1 block w-full rounded-lg border border-border-strong bg-surface-base px-3 py-2 text-sm text-text-primary"
        />
      </div>
    </div>

    <div class="mt-4 flex flex-wrap items-center justify-between gap-4 border-t border-border-subtle pt-4">
      <div class="flex flex-wrap items-center gap-4">
        <label class="inline-flex items-center gap-2 text-sm text-text-primary">
          <input
            id="filter-mappable"
            v-model="form.mappable_only"
            type="checkbox"
            :disabled="disabled"
            class="h-4 w-4 rounded border-border-strong"
          />
          <span>Mostrar solo establecimientos con ubicación verificada en mapa</span>
        </label>

        <div class="flex items-center gap-2">
          <label for="filter-sort" class="text-sm font-semibold text-text-primary">
            Ordenar por:
          </label>
          <select
            id="filter-sort"
            v-model="form.sort"
            :disabled="disabled"
            class="rounded-lg border border-border-strong bg-surface-base px-2.5 py-1.5 text-sm text-text-primary"
          >
            <option value="name_asc">Nombre (A–Z)</option>
            <option value="name_desc">Nombre (Z–A)</option>
            <option value="category_asc">Categoría</option>
            <option value="relevance">Relevancia</option>
          </select>
        </div>
      </div>

      <div class="flex items-center gap-2">
        <button
          type="button"
          :disabled="disabled"
          class="rounded-lg border border-border-strong bg-surface-base px-4 py-2 text-sm font-semibold text-text-primary hover:bg-surface-muted disabled:opacity-50"
          @click="handleReset"
        >
          Limpiar filtros
        </button>
        <button
          type="submit"
          :disabled="disabled"
          class="rounded-lg bg-action-primary px-5 py-2 text-sm font-bold text-action-primary-text hover:bg-action-primary-hover disabled:opacity-50"
        >
          Buscar
        </button>
      </div>
    </div>
  </form>
</template>
