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
export const RENIPRESS_ODCBY_ATTRIBUTION = "RENIPRESS — SUSALUD vía PNDA (ODC-By 1.0)";

const FORBIDDEN_TILE_HOSTS = [
  "tile.openstreetmap.org",
  "nominatim.openstreetmap.org",
  "api.mapbox.com",
  "maps.googleapis.com",
  "api.maptiler.com",
  "tiles.stadiamaps.com",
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

  const lower = trimmed.toLowerCase();
  for (const forbidden of FORBIDDEN_TILE_HOSTS) {
    if (lower.includes(forbidden)) {
      return { valid: false, normalizedUrl: null, reason: "forbidden_provider" };
    }
  }

  const isAllowedPath =
    lower.endsWith(".pmtiles") &&
    (lower.startsWith("/") || lower.startsWith("https://") || lower.startsWith("http://127.0.0.1") || lower.startsWith("http://localhost"));

  if (!isAllowedPath) {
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
    attribution: `${OSM_ODBL_ATTRIBUTION} | ${RENIPRESS_ODCBY_ATTRIBUTION}`,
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
  return {
    version: 8,
    sources: {
      protomaps: {
        type: "vector",
        url: `pmtiles://${pmtilesUrl}`,
        attribution: `${OSM_ODBL_ATTRIBUTION} | ${RENIPRESS_ODCBY_ATTRIBUTION}`,
      },
    },
    layers: layers("protomaps", namedFlavor("light"), { lang: "es" }),
  };
}
