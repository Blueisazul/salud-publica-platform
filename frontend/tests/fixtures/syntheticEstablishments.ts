/**
 * FIXTURES SINTETICOS FICTICIOS EXCLUSIVAMENTE PARA PRUEBAS AUTOMATIZADAS.
 * No corresponden a establecimientos reales de RENIPRESS ni forman parte del catalogo.
 */

import type {
  EstablishmentDetailResponse,
  EstablishmentListResponse,
  EstablishmentLocationsResponse,
} from "../../src/types/establishments";

export const SYNTHETIC_FIXTURE_LIST_RESPONSE: EstablishmentListResponse = {
  meta: {
    total: 2,
    page: 1,
    page_size: 20,
    total_pages: 1,
  },
  data: [
    {
      id: "est_00009001",
      cod_ipress: "00009001",
      name: "CENTRO DE SALUD FICTICIO PRUEBA VERIFICADA",
      category: "I-3",
      institution: "MINSA",
      sector: "PUBLICO",
      status: "ACTIVO",
      address: "AV. PRUEBA SINTETICA 100",
      ubigeo: "150101",
      department: "LIMA",
      province: "LIMA",
      district: "LIMA",
      location: {
        is_mappable: true,
        confidence_state: "COINCIDENTE_CON_DISTRITO",
        precision_level: "EXACTA",
        corroboration_result: "MATCH_INTERIOR",
        lat: -12.046374,
        lon: -77.042793,
        warning_message: null,
      },
      provenance: {
        source_code: "SRC-01",
        source_name: "RENIPRESS (Fixture sintético)",
        institution: "SUSALUD",
        license: "ODC-By 1.0",
        source_snapshot_date: "2026-11-30",
        captured_at: "2026-12-01T10:00:00Z",
        last_verified_at: "2026-12-02T10:00:00Z",
      },
    },
    {
      id: "est_00009002",
      cod_ipress: "00009002",
      name: "POSTA FICTICIA SIN COORDENADAS VALIDADAS",
      category: "I-1",
      institution: "MINSA",
      sector: "PUBLICO",
      status: "ACTIVO",
      address: "JR. EJEMPLO SIN MAPA 202",
      ubigeo: "160109",
      department: "LORETO",
      province: "MAYNAS",
      district: "PUTUMAYO",
      location: {
        is_mappable: false,
        confidence_state: "DECLARADA_EN_PERU",
        precision_level: "NINGUNA",
        corroboration_result: "NO_COVERAGE",
        lat: null,
        lon: null,
        warning_message:
          "Este establecimiento está activo en RENIPRESS, pero su distrito (UBIGEO) no cuenta con cobertura poligonal en el corte territorial vigente del IGN.",
      },
      provenance: {
        source_code: "SRC-01",
        source_name: "RENIPRESS (Fixture sintético)",
        institution: "SUSALUD",
        license: "ODC-By 1.0",
        source_snapshot_date: "2026-11-30",
        captured_at: "2026-12-01T10:00:00Z",
        last_verified_at: "2026-12-02T10:00:00Z",
      },
    },
  ],
};

export const SYNTHETIC_FIXTURE_LOCATIONS_RESPONSE: EstablishmentLocationsResponse = {
  type: "FeatureCollection",
  meta: {
    mapped_count: 1,
    total_mapped_matching: 1,
    unmapped_matching_count: 1,
    limit: 500,
    truncated: false,
    crs: "EPSG:4326",
  },
  features: [
    {
      type: "Feature",
      id: "est_00009001",
      geometry: {
        type: "Point",
        coordinates: [-77.042793, -12.046374],
      },
      properties: {
        cod_ipress: "00009001",
        name: "CENTRO DE SALUD FICTICIO PRUEBA VERIFICADA",
        category: "I-3",
        sector: "PUBLICO",
        confidence_state: "COINCIDENTE_CON_DISTRITO",
        precision_level: "EXACTA",
        ubigeo: "150101",
      },
    },
  ],
};

export const SYNTHETIC_FIXTURE_DETAIL_NON_MAPPABLE: EstablishmentDetailResponse = {
  data: {
    ...SYNTHETIC_FIXTURE_LIST_RESPONSE.data[1],
    classification: "PUESTO DE SALUD (FIXTURE)",
    facility_type: "ESTABLECIMIENTO SIN INTERNAMIENTO",
    organization_name: "MINISTERIO DE SALUD",
    disa: "DIRESA LORETO",
    red: "RED FICTICIA",
    microred: "MICRORED FICTICIA",
    phone: null,
    phone_warning: null,
    schedule_text: null,
    schedule_warning: null,
    provenance: {
      ...SYNTHETIC_FIXTURE_LIST_RESPONSE.data[1].provenance,
      official_source_url: "https://www.datosabiertos.gob.pe/",
      attribution_text:
        "Fuente oficial: RENIPRESS (SUSALUD vía PNDA), licencia ODC-By 1.0 (fixture sintético).",
      known_limitations: [
        "Los datos reflejan el último corte oficial aprobado y no garantizan disponibilidad en tiempo real.",
      ],
    },
    disclaimer:
      "SANVIA es una plataforma informativa independiente y no representa al MINSA ni a SUSALUD.",
  },
};
