import axe from "axe-core";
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

async function runAxeCheck(element: Element) {
  return axe.run(element, {
    rules: {
      // happy-dom no calcula estilos CSS computados de contraste; los pares hex
      // estan verificados matematicamente en docs/design-system/design-tokens.md (24/24 PASS)
      "color-contrast": { enabled: false },
    },
  });
}

describe("WCAG 2.2 AA automated accessibility checks (axe-core)", () => {
  it("DirectoryView has zero axe-core violations", async () => {
    const mockClient = {
      listEstablishments: vi.fn().mockResolvedValue(SYNTHETIC_FIXTURE_LIST_RESPONSE),
      listLocations: vi.fn().mockResolvedValue(SYNTHETIC_FIXTURE_LOCATIONS_RESPONSE),
    } as unknown as EstablishmentsApiClient;

    const router = createRouter({ history: createMemoryHistory(), routes });
    router.push("/");
    await router.isReady();

    const container = document.createElement("div");
    document.body.appendChild(container);

    const wrapper = mount(DirectoryView, {
      attachTo: container,
      props: { apiClient: mockClient, pmtilesUrlOverride: "", webGlOverride: false },
      global: { plugins: [router] },
    });
    await flushPromises();

    const results = await runAxeCheck(wrapper.element);
    wrapper.unmount();
    container.remove();

    expect(results.violations).toEqual([]);
  });

  it("EstablishmentDetailView has zero axe-core violations", async () => {
    const mockClient = {
      getEstablishmentDetail: vi.fn().mockResolvedValue(SYNTHETIC_FIXTURE_DETAIL_NON_MAPPABLE),
    } as unknown as EstablishmentsApiClient;

    const router = createRouter({ history: createMemoryHistory(), routes });
    router.push("/directorio/00009002");
    await router.isReady();

    const container = document.createElement("div");
    document.body.appendChild(container);

    const wrapper = mount(EstablishmentDetailView, {
      attachTo: container,
      props: { codIpress: "00009002", apiClient: mockClient },
      global: { plugins: [router] },
    });
    await flushPromises();

    const results = await runAxeCheck(wrapper.element);
    wrapper.unmount();
    container.remove();

    expect(results.violations).toEqual([]);
  });
});
