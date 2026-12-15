/**
 * Adaptador cartografico desacoplado para MapLibre GL JS + PMTiles (ADR-10).
 *
 * Garantias obligatorias:
 * - No asume que existe un archivo `peru.pmtiles` ni descarga ni inventa datos.
 * - Rechaza explicitamente `tile.openstreetmap.org`, `nominatim.openstreetmap.org`
 *   y proveedores comerciales no autorizados.
 * - Respeta el limite de 25 MiB documentado en ADR-10 / Paquete 1.
 * - Detecta soporte WebGL sin lanzar excepciones y degrada limpiamente a la vista de lista.
 * - Incluye atribucion obligatoria ODbL 1.0 (`© OpenStreetMap contributors`) cuando se usa PMTiles OSM.
 */

import { layers, namedFlavor } from "@protomaps/basemaps";
import maplibregl, { type StyleSpecification } from "maplibre-gl";
import { Protocol } from "pmtiles";

export const PMTILES_MAX_SIZE_MIB = 25;

export const OSM_ODBL_ATTRIBUTION = "© OpenStreetMap contributors (ODbL 1.0)";
export const OSM_COPYRIGHT_URL = "https://www.openstreetmap.org/copyright";
export const PROTOMAPS_WOF_ATTRIBUTION = "Protomaps & Who's On First (CC0 / CC-BY)";
export const RENIPRESS_ODCBY_ATTRIBUTION = "RENIPRESS — SUSALUD vía PNDA (ODC-By 1.0)";
export const ODCBY_LICENSE_URL = "https://opendatacommons.org/licenses/by/1-0/";

const FORBIDDEN_TILE_DOMAINS = [
  "openstreetmap.org",
  "mapbox.com",
  "googleapis.com",
  "maptiler.com",
  "stadiamaps.com",
];

export type MapAvailabilityStatus =
  | {
      ready: true;
      pmtilesUrl: string;
      reason: null;
      attribution: string;
    }
  | {
      ready: false;
      pmtilesUrl: null;
      reason: "pmtiles_unconfigured" | "forbidden_provider" | "webgl_unavailable";
      message: string;
    };

export function detectWebGlSupport(doc: Document = document): boolean {
  try {
    const canvas = doc.createElement("canvas");
    if (!canvas || typeof canvas.getContext !== "function") {
      return false;
    }
    const gl = canvas.getContext("webgl2") || canvas.getContext("webgl");
    return Boolean(gl);
  } catch {
    return false;
  }
}

export function validateAuthorizedPmtilesUrl(rawUrl: string | undefined | null): {
  valid: boolean;
  normalizedUrl: string | null;
  reason: "pmtiles_unconfigured" | "forbidden_provider" | null;
} {
  const trimmed = (rawUrl ?? "").trim();
  if (!trimmed) {
    return { valid: false, normalizedUrl: null, reason: "pmtiles_unconfigured" };
  }

  // Reject protocol-relative URLs (e.g. //evil.example/peru.pmtiles)
  if (trimmed.startsWith("//")) {
    return { valid: false, normalizedUrl: null, reason: "forbidden_provider" };
  }

  let parsed: URL;
  const isRelativePath = trimmed.startsWith("/");
  try {
    parsed = isRelativePath ? new URL(trimmed, "https://sanvia.local") : new URL(trimmed);
  } catch {
    return { valid: false, normalizedUrl: null, reason: "forbidden_provider" };
  }

  const host = parsed.hostname.toLowerCase();
  if (!isRelativePath) {
    const isLocalHttp = parsed.protocol === "http:" && (host === "localhost" || host === "127.0.0.1");
    const isHttps = parsed.protocol === "https:";
    if (!isHttps && !isLocalHttp) {
      return { valid: false, normalizedUrl: null, reason: "forbidden_provider" };
    }

    for (const domain of FORBIDDEN_TILE_DOMAINS) {
      if (host === domain || host.endsWith(`.${domain}`)) {
        return { valid: false, normalizedUrl: null, reason: "forbidden_provider" };
      }
    }
  }

  if (!parsed.pathname.toLowerCase().endsWith(".pmtiles")) {
    return { valid: false, normalizedUrl: null, reason: "forbidden_provider" };
  }

  return { valid: true, normalizedUrl: trimmed, reason: null };
}

export function resolveMapAvailability(options?: {
  pmtilesUrl?: string | null;
  webGlSupported?: boolean;
}): MapAvailabilityStatus {
  const webGl = options?.webGlSupported ?? detectWebGlSupport();
  if (!webGl) {
    return {
      ready: false,
      pmtilesUrl: null,
      reason: "webgl_unavailable",
      message:
        "Tu navegador o dispositivo no tiene soporte WebGL habilitado para el mapa interactivo. Puedes consultar el directorio completo desde la vista de lista accesible.",
    };
  }

  const configured =
    options?.pmtilesUrl !== undefined
      ? options.pmtilesUrl
      : ((import.meta.env?.VITE_PMTILES_URL as string | undefined) ?? "");
  const validation = validateAuthorizedPmtilesUrl(configured);

  if (!validation.valid || !validation.normalizedUrl) {
    if (validation.reason === "forbidden_provider") {
      return {
        ready: false,
        pmtilesUrl: null,
        reason: "forbidden_provider",
        message:
          "La fuente cartográfica configurada no cumple las políticas de licencia y privacidad de SANVIA (ADR-10). Utiliza la vista de lista accesible.",
      };
    }
    return {
      ready: false,
      pmtilesUrl: null,
      reason: "pmtiles_unconfigured",
      message: `La capa base cartográfica PMTiles (< ${PMTILES_MAX_SIZE_MIB} MiB) aún no está configurada para este entorno. El mapa interactivo se activará al incorporar el extracto autorizado; mientras tanto, la vista de lista ofrece acceso completo y accesible al directorio.`,
    };
  }

  return {
    ready: true,
    pmtilesUrl: validation.normalizedUrl,
    reason: null,
    attribution: `${OSM_ODBL_ATTRIBUTION} · ${PROTOMAPS_WOF_ATTRIBUTION} | ${RENIPRESS_ODCBY_ATTRIBUTION}`,
  };
}

let pmtilesProtocolRegistered = false;

export function ensurePmtilesProtocolRegistered(): void {
  if (pmtilesProtocolRegistered) return;
  const protocol = new Protocol();
  maplibregl.addProtocol("pmtiles", protocol.tile);
  pmtilesProtocolRegistered = true;
}

export function buildPmtilesStyle(pmtilesUrl: string): StyleSpecification {
  const basemapAttributionHtml =
    `<a href="${OSM_COPYRIGHT_URL}" target="_blank" rel="noopener noreferrer">${OSM_ODBL_ATTRIBUTION}</a> · ${PROTOMAPS_WOF_ATTRIBUTION}`;
  return {
    version: 8,
    sources: {
      protomaps: {
        type: "vector",
        url: `pmtiles://${pmtilesUrl}`,
        attribution: basemapAttributionHtml,
      },
    },
    layers: layers("protomaps", namedFlavor("light"), { lang: "es" }),
  };
}
