import { mount } from "@vue/test-utils";
import { beforeEach, describe, expect, it, vi } from "vitest";
import {
  buildPmtilesStyle,
  OSM_COPYRIGHT_URL,
  OSM_ODBL_ATTRIBUTION,
  PROTOMAPS_WOF_ATTRIBUTION,
  resolveMapAvailability,
  validateAuthorizedPmtilesUrl,
} from "../src/services/pmtilesAdapter";

const listeners = new Map<string, Array<(...args: unknown[]) => void>>();
const mockRemove = vi.fn();
const mockAddControl = vi.fn();
const mockAddSource = vi.fn();
const mockAddLayer = vi.fn();
const mockHasImage = vi.fn(() => false);
const mockAddImage = vi.fn();

vi.mock("maplibre-gl", () => {
  class MockMap {
    on(event: string, cbOrLayer: unknown, maybeCb?: (...args: unknown[]) => void) {
      const cb = typeof cbOrLayer === "function" ? (cbOrLayer as (...args: unknown[]) => void) : maybeCb;
      if (cb) {
        const list = listeners.get(event) ?? [];
        list.push(cb);
        listeners.set(event, list);
      }
    }
    addControl = mockAddControl;
    addSource = mockAddSource;
    addLayer = mockAddLayer;
    hasImage = mockHasImage;
    addImage = mockAddImage;
    getSource = vi.fn();
    remove = mockRemove;
  }
  class MockNavigationControl {}
  return {
    default: {
      Map: MockMap,
      NavigationControl: MockNavigationControl,
      addProtocol: vi.fn(),
    },
  };
});

import EstablishmentMap from "../src/components/EstablishmentMap.vue";

describe("pmtilesAdapter (ADR-10 decoupled cartography)", () => {
  beforeEach(() => {
    listeners.clear();
    mockRemove.mockClear();
    mockAddControl.mockClear();
    mockAddSource.mockClear();
    mockAddLayer.mockClear();
  });

  it("reports pmtiles_unconfigured when VITE_PMTILES_URL is empty", () => {
    const status = resolveMapAvailability({ pmtilesUrl: "", webGlSupported: true });
    expect(status.ready).toBe(false);
    if (!status.ready) {
      expect(status.reason).toBe("pmtiles_unconfigured");
    }
  });

  it("reports webgl_unavailable when browser lacks WebGL support", () => {
    const status = resolveMapAvailability({
      pmtilesUrl: "/tiles/peru.pmtiles",
      webGlSupported: false,
    });
    expect(status.ready).toBe(false);
    if (!status.ready) {
      expect(status.reason).toBe("webgl_unavailable");
    }
  });

  it("rejects forbidden external tile providers and URL bypass tricks", () => {
    const invalidUrls = [
      "https://tile.openstreetmap.org/{z}/{x}/{y}.png",
      "https://nominatim.openstreetmap.org/search",
      "https://api.mapbox.com/tiles.pmtiles",
      "https://a.tiles.mapbox.com/peru.pmtiles",
      "https://maps.googleapis.com/maps.pmtiles",
      "https://api.maptiler.com/peru.pmtiles",
      "https://tiles.stadiamaps.com/peru.pmtiles",
      "//evil.example/peru.pmtiles",
      "http://localhost.evil.com/peru.pmtiles",
      "http://127.0.0.1.evil.com/peru.pmtiles",
      "https://evil.example/track?x=.pmtiles",
      "https://evil.example/track#.pmtiles",
      "http://insecure.example/peru.pmtiles",
    ];
    for (const url of invalidUrls) {
      expect(validateAuthorizedPmtilesUrl(url).valid, `should reject ${url}`).toBe(false);
    }

    const status = resolveMapAvailability({
      pmtilesUrl: "https://tile.openstreetmap.org/peru.pmtiles",
      webGlSupported: true,
    });
    expect(status.ready).toBe(false);
    if (!status.ready) {
      expect(status.reason).toBe("forbidden_provider");
    }
  });

  it("accepts authorized local, cache-busted, or HTTPS .pmtiles URLs with mandatory attribution", () => {
    expect(validateAuthorizedPmtilesUrl("/tiles/peru.pmtiles?v=20261215").valid).toBe(true);
    expect(validateAuthorizedPmtilesUrl("http://127.0.0.1:5173/tiles/peru.pmtiles").valid).toBe(true);
    expect(validateAuthorizedPmtilesUrl("https://cdn.sanvia.example/peru.pmtiles").valid).toBe(true);

    const status = resolveMapAvailability({
      pmtilesUrl: "/assets/peru-compact.pmtiles",
      webGlSupported: true,
    });
    expect(status.ready).toBe(true);
    if (status.ready) {
      expect(status.pmtilesUrl).toBe("/assets/peru-compact.pmtiles");
      expect(status.attribution).toContain(OSM_ODBL_ATTRIBUTION);
      expect(status.attribution).toContain(PROTOMAPS_WOF_ATTRIBUTION);
    }
  });

  it("builds a MapLibre v8 style targeting pmtiles:// with Protomaps layers and OSM link attribution", () => {
    const style = buildPmtilesStyle("/tiles/peru.pmtiles");
    expect(style.version).toBe(8);
    const source = style.sources?.protomaps as { type: string; url: string; attribution: string } | undefined;
    expect(source).toBeDefined();
    expect(source?.type).toBe("vector");
    expect(source?.url).toBe("pmtiles:///tiles/peru.pmtiles");
    expect(source?.attribution).toContain(OSM_ODBL_ATTRIBUTION);
    expect(source?.attribution).toContain(OSM_COPYRIGHT_URL);
    expect(source?.attribution).toContain(PROTOMAPS_WOF_ATTRIBUTION);

    const sourceLayers = new Set(
      (style.layers ?? [])
        .map((layer) => ("source-layer" in layer ? layer["source-layer"] : undefined))
        .filter((name): name is string => typeof name === "string"),
    );
    expect(sourceLayers.has("earth")).toBe(true);
    expect(sourceLayers.has("water")).toBe(true);
    expect(sourceLayers.has("roads")).toBe(true);
    expect(sourceLayers.has("boundaries")).toBe(true);
    expect(sourceLayers.has("places")).toBe(true);

    const serialized = JSON.stringify(style).toLowerCase();
    expect(serialized).not.toContain("tile.openstreetmap.org");
    expect(serialized).not.toContain("nominatim.openstreetmap.org");
  });

  it("cleans up MapLibre instance and displays accurate error banner on fatal PMTiles load failure", async () => {
    const wrapper = mount(EstablishmentMap, {
      props: {
        locations: null,
        selectedCodIpress: null,
        pmtilesUrlOverride: "/tiles/peru.pmtiles",
        webGlOverride: true,
      },
    });

    const errorHandlers = listeners.get("error") ?? [];
    expect(errorHandlers.length).toBeGreaterThan(0);
    errorHandlers[0]();
    await wrapper.vm.$nextTick();

    expect(mockRemove).toHaveBeenCalledTimes(1);
    expect(wrapper.text()).toContain("No se pudo cargar el mapa interactivo");
    expect(wrapper.text()).toContain("Ir a la vista de lista");

    await wrapper.find("button").trigger("click");
    expect(wrapper.emitted("switch-to-list")).toHaveLength(1);
    wrapper.unmount();
  });

  it("cleans up MapLibre instance on unmount and degrades cleanly when WebGL is unavailable", () => {
    const mountedMap = mount(EstablishmentMap, {
      props: {
        locations: null,
        selectedCodIpress: null,
        pmtilesUrlOverride: "/tiles/peru.pmtiles",
        webGlOverride: true,
      },
    });
    mountedMap.unmount();
    expect(mockRemove).toHaveBeenCalledTimes(1);

    const noWebGl = mount(EstablishmentMap, {
      props: {
        locations: null,
        selectedCodIpress: null,
        pmtilesUrlOverride: "/tiles/peru.pmtiles",
        webGlOverride: false,
      },
    });
    expect(noWebGl.text()).toContain("Mapa no disponible sin WebGL");
    noWebGl.unmount();
  });
});
