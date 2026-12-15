import { describe, expect, it } from "vitest";
import {
  OSM_ODBL_ATTRIBUTION,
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
});
