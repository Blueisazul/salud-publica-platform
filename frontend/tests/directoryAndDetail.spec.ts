import { flushPromises, mount } from "@vue/test-utils";
import { createMemoryHistory, createRouter } from "vue-router";
import { describe, expect, it, vi } from "vitest";
import DirectoryView from "../src/views/DirectoryView.vue";
import EstablishmentDetailView from "../src/views/EstablishmentDetailView.vue";
import { EstablishmentsApiClient } from "../src/services/establishmentsApi";
import { routes } from "../src/router";
import {
  SYNTHETIC_FIXTURE_DETAIL_NON_MAPPABLE,
  SYNTHETIC_FIXTURE_LIST_RESPONSE,
  SYNTHETIC_FIXTURE_LOCATIONS_RESPONSE,
} from "./fixtures/syntheticEstablishments";

function createTestRouter(initialPath = "/") {
  const router = createRouter({
    history: createMemoryHistory(),
    routes,
  });
  router.push(initialPath);
  return router;
}

describe("DirectoryView & EstablishmentDetailView (F4-05)", () => {
  it("renders synthetic establishments, supports search filters, pagination, and distinguishes non-mappable items", async () => {
    const mockClient = {
      listEstablishments: vi.fn().mockResolvedValue(SYNTHETIC_FIXTURE_LIST_RESPONSE),
      listLocations: vi.fn().mockResolvedValue(SYNTHETIC_FIXTURE_LOCATIONS_RESPONSE),
    } as unknown as EstablishmentsApiClient;

    const router = createTestRouter("/");
    await router.isReady();

    const wrapper = mount(DirectoryView, {
      props: {
        apiClient: mockClient,
        pmtilesUrlOverride: "",
        webGlOverride: false,
      },
      global: { plugins: [router] },
    });

    await flushPromises();

    expect(wrapper.text()).toContain("CENTRO DE SALUD FICTICIO PRUEBA VERIFICADA");
    expect(wrapper.text()).toContain("POSTA FICTICIA SIN COORDENADAS VALIDADAS");
    expect(wrapper.text()).toContain("Ubicación no corroborada — sin pin en mapa");

    await wrapper.get("#filter-q").setValue("Hospital");
    await wrapper.get("#filter-sector").setValue("PUBLICO");
    await wrapper.get("#filter-category").setValue("I-3");
    await wrapper.get("#filter-mappable").setValue(true);
    await wrapper.get("form").trigger("submit");
    await flushPromises();

    expect(mockClient.listEstablishments).toHaveBeenLastCalledWith(
      expect.objectContaining({
        q: "Hospital",
        sector: "PUBLICO",
        category: "I-3",
        mappable_only: true,
        page: 1,
      }),
      expect.any(AbortSignal),
    );

    // Cambia a pestaña de mapa sin WebGL ni PMTiles y verifica degradación controlada
    await wrapper.get("#tab-map").trigger("click");
    await vi.dynamicImportSettled();
    await flushPromises();
    expect(wrapper.text()).toContain("Mapa no disponible sin WebGL");
    expect(wrapper.text()).toContain("1 establecimientos adicionales sin ubicación mapeable");
    await wrapper.get("button:not([role='tab'])").trigger("click");
  });

  it("displays HTTP 503 catalog disabled clearly instead of an empty catalog", async () => {
    const mockFetch = vi.fn().mockResolvedValue(
      new Response(
        JSON.stringify({
          type: "https://sanvia.pe/problems/catalog-disabled",
          title: "Catalogo publico deshabilitado",
          status: 503,
          detail: "Catalogo publico desactivado por configuracion.",
        }),
        { status: 503, headers: { "Content-Type": "application/problem+json" } },
      ),
    );
    const client = new EstablishmentsApiClient({ fetchImpl: mockFetch });
    const router = createTestRouter("/");
    await router.isReady();

    const wrapper = mount(DirectoryView, {
      props: { apiClient: client },
      global: { plugins: [router] },
    });
    await flushPromises();

    expect(wrapper.text()).toContain("Catálogo público temporalmente deshabilitado (HTTP 503)");
    expect(wrapper.text()).not.toContain("No se encontraron establecimientos");
  });

  it("renders non-mappable establishment detail with warning, provenance, and no placeholder phones", async () => {
    const mockClient = {
      getEstablishmentDetail: vi.fn().mockResolvedValue(SYNTHETIC_FIXTURE_DETAIL_NON_MAPPABLE),
    } as unknown as EstablishmentsApiClient;

    const router = createTestRouter("/directorio/00009002");
    await router.isReady();

    const wrapper = mount(EstablishmentDetailView, {
      props: {
        codIpress: "00009002",
        apiClient: mockClient,
      },
      global: { plugins: [router] },
    });
    await flushPromises();

    expect(wrapper.text()).toContain("POSTA FICTICIA SIN COORDENADAS VALIDADAS");
    expect(wrapper.text()).toContain("Ubicación no mapeable en mapa");
    expect(wrapper.text()).toContain("No disponible en el registro oficial");
    expect(wrapper.text()).toContain("ODC-By 1.0");
  });
});
