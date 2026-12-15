import { describe, expect, it } from "vitest";
import {
  buildPmtilesStyle,
  OSM_ODBL_ATTRIBUTION,
  RENIPRESS_ODCBY_ATTRIBUTION,
  resolveMapAvailability,
  validateAuthorizedPmtilesUrl,
} from "../src/services/pmtilesAdapter";

describe("pmtilesAdapter (ADR-10 decoupled cartography)", () => {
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

  it("rejects forbidden external tile providers (OSM public tiles, Nominatim, Mapbox, Google)", () => {
    expect(validateAuthorizedPmtilesUrl("https://tile.openstreetmap.org/{z}/{x}/{y}.png").valid).toBe(false);
    expect(validateAuthorizedPmtilesUrl("https://nominatim.openstreetmap.org/search").valid).toBe(false);
    expect(validateAuthorizedPmtilesUrl("https://api.mapbox.com/tiles.pmtiles").valid).toBe(false);
    expect(validateAuthorizedPmtilesUrl("https://maps.googleapis.com/maps.pmtiles").valid).toBe(false);

    const status = resolveMapAvailability({
      pmtilesUrl: "https://tile.openstreetmap.org/peru.pmtiles",
      webGlSupported: true,
    });
    expect(status.ready).toBe(false);
    if (!status.ready) {
      expect(status.reason).toBe("forbidden_provider");
    }
  });

  it("accepts authorized local or HTTPS .pmtiles URL and includes ODbL 1.0 attribution", () => {
    const status = resolveMapAvailability({
      pmtilesUrl: "/assets/peru-compact.pmtiles",
      webGlSupported: true,
    });
    expect(status.ready).toBe(true);
    if (status.ready) {
      expect(status.pmtilesUrl).toBe("/assets/peru-compact.pmtiles");
      expect(status.attribution).toContain(OSM_ODBL_ATTRIBUTION);
    }
  });

  it("builds a MapLibre v8 style targeting pmtiles:// with Protomaps layers and mandatory attribution", () => {
    const style = buildPmtilesStyle("/tiles/peru.pmtiles");
    expect(style.version).toBe(8);
    const source = style.sources?.protomaps as { type: string; url: string; attribution: string } | undefined;
    expect(source).toBeDefined();
    expect(source?.type).toBe("vector");
    expect(source?.url).toBe("pmtiles:///tiles/peru.pmtiles");
    expect(source?.attribution).toContain(OSM_ODBL_ATTRIBUTION);
    expect(source?.attribution).toContain(RENIPRESS_ODCBY_ATTRIBUTION);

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
});
