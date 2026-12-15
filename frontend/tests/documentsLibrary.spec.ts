/**
 * Pruebas unitarias, de componentes y accesibilidad (axe-core) para la Biblioteca
 * Documental y Normativa (F5). Utiliza exclusivamente fixtures sinteticos ficticios.
 */

import axe from "axe-core";
import { flushPromises, mount } from "@vue/test-utils";
import { createMemoryHistory, createRouter } from "vue-router";
import { describe, expect, it, vi } from "vitest";
import { DocumentsApiClient } from "../src/services/documentsApi";
import type { DocumentDetailResponse, DocumentListResponse } from "../src/types/documents";
import { routes } from "../src/router";
import DocumentDetailView from "../src/views/DocumentDetailView.vue";
import NormativeLibraryView from "../src/views/NormativeLibraryView.vue";

const SYNTHETIC_DOC_LIST: DocumentListResponse = {
  meta: {
    total: 2,
    page: 1,
    page_size: 20,
    total_pages: 1,
    include_superseded: true,
  },
  data: [
    {
      id: 101,
      norm_number: "RM 500-2026-MINSA-FIX",
      title: "Norma Ficticia de Vigencia No Verificada",
      document_type: "RM",
      institution: "MINSA",
      subjects: ["salud_publica"],
      published_at: null,
      effective_from: null,
      validity_status: "NO_VERIFICADA",
      publication_status: "PUBLICADO",
      superseded_by_document_id: null,
      superseded_warning: null,
      requires_noindex: false,
      last_reviewed_at: "2026-12-10T10:00:00Z",
      official_url: "https://www.gob.pe/institucion/minsa/normas-legales/500",
      pdf_url: null,
      disclaimer_code: "SANVIA_NON_CLINICAL_NON_LEGAL_V1",
    },
    {
      id: 100,
      norm_number: "RM 100-2020-MINSA-FIX",
      title: "Norma Ficticia Sustituida Historica",
      document_type: "RM",
      institution: "MINSA",
      subjects: ["salud_publica"],
      published_at: "2020-05-01",
      effective_from: "2020-05-02",
      validity_status: "DEROGADA",
      publication_status: "SUSTITUIDO",
      superseded_by_document_id: 101,
      superseded_warning: "DOCUMENTO SUSTITUIDO — NO VIGENTE",
      requires_noindex: true,
      last_reviewed_at: "2026-12-10T10:00:00Z",
      official_url: "https://www.gob.pe/institucion/minsa/normas-legales/100",
      pdf_url: null,
      disclaimer_code: "SANVIA_NON_CLINICAL_NON_LEGAL_V1",
    },
  ],
};

const SYNTHETIC_DOC_DETAIL_SUPERSEDED: DocumentDetailResponse = {
  data: {
    ...SYNTHETIC_DOC_LIST.data[1],
    organization_name: "Ministerio de Salud (Fixture)",
    version: {
      version_label: "v1",
      captured_at: "2026-12-01T00:00:00Z",
      extraction_method: "HTML_METADATA",
      file_sha256: null,
      summary_plain_language: "Resumen ficticio de norma historica.",
    },
    versions: [
      {
        version_label: "v1",
        captured_at: "2026-12-01T00:00:00Z",
        extraction_method: "HTML_METADATA",
        file_sha256: null,
        summary_plain_language: "Resumen ficticio de norma historica.",
      },
    ],
    official_sources: [
      {
        official_url: "https://www.gob.pe/institucion/minsa/normas-legales/100",
        pdf_url: null,
        is_primary_official: true,
        redistribution_policy: "METADATA_AND_LINK",
        last_http_status: 200,
        last_checked_at: "2026-12-10T00:00:00Z",
      },
    ],
    relationships: {
      outgoing: [],
      incoming: [
        {
          relation_type: "SUSTITUYE",
          document_id: 101,
          norm_number: "RM 500-2026-MINSA-FIX",
          title: "Norma Ficticia de Vigencia No Verificada",
          validity_status: "NO_VERIFICADA",
          effective_date: "2026-12-01",
          verified: true,
        },
      ],
    },
    provenance: {
      source_code: "SRC-04",
      source_name: "Gob.pe / MINSA (Fixture)",
      institution: "MINSA",
      redistribution_policy: "METADATA_AND_LINK",
      captured_at: "2026-12-01T00:00:00Z",
      last_reviewed_at: "2026-12-10T10:00:00Z",
    },
    disclaimer:
      "La localización de un documento oficial en SANVIA es estrictamente informativa y no equivale a interpretación jurídica ni recomendación sanitaria.",
  },
};

describe("Normative Library (F5)", () => {
  it("renders list with unknown validity, missing dates, superseded warning, external official links, and zero axe violations", async () => {
    const mockClient = {
      listDocuments: vi.fn().mockResolvedValue(SYNTHETIC_DOC_LIST),
    } as unknown as DocumentsApiClient;

    const router = createRouter({ history: createMemoryHistory(), routes });
    router.push("/normativa");
    await router.isReady();

    const container = document.createElement("div");
    document.body.appendChild(container);

    const wrapper = mount(NormativeLibraryView, {
      attachTo: container,
      props: { apiClient: mockClient },
      global: { plugins: [router] },
    });
    await flushPromises();

    expect(wrapper.text()).toContain("Vigencia no verificada");
    expect(wrapper.text()).toContain("No registrada");
    expect(wrapper.text()).toContain("DOCUMENTO SUSTITUIDO — NO VIGENTE");
    const extLink = wrapper.get('a[target="_blank"]');
    expect(extLink.attributes("rel")).toContain("noopener");

    const results = await axe.run(wrapper.element, {
      rules: { "color-contrast": { enabled: false } },
    });
    wrapper.unmount();
    container.remove();
    expect(results.violations).toEqual([]);
  });

  it("handles HTTP 503 clearly when public library is disabled", async () => {
    const mockFetch = vi.fn().mockResolvedValue(
      new Response(
        JSON.stringify({
          type: "https://sanvia.pe/problems/catalog-disabled",
          title: "Catalogo deshabilitado",
          status: 503,
          detail: "Biblioteca deshabilitada temporalmente.",
        }),
        { status: 503, headers: { "Content-Type": "application/problem+json" } },
      ),
    );
    const client = new DocumentsApiClient({ fetchImpl: mockFetch });
    const router = createRouter({ history: createMemoryHistory(), routes });
    router.push("/normativa");
    await router.isReady();

    const wrapper = mount(NormativeLibraryView, {
      props: { apiClient: client },
      global: { plugins: [router] },
    });
    await flushPromises();

    expect(wrapper.text()).toContain("Biblioteca documental temporalmente deshabilitada (HTTP 503)");
  });

  it("renders superseded document detail with warning, successor link, disclaimer, and zero axe violations", async () => {
    const mockClient = {
      getDocumentDetail: vi.fn().mockResolvedValue(SYNTHETIC_DOC_DETAIL_SUPERSEDED),
    } as unknown as DocumentsApiClient;

    const router = createRouter({ history: createMemoryHistory(), routes });
    router.push("/normativa/100");
    await router.isReady();

    const container = document.createElement("div");
    document.body.appendChild(container);

    const wrapper = mount(DocumentDetailView, {
      attachTo: container,
      props: { id: "100", apiClient: mockClient },
      global: { plugins: [router] },
    });
    await flushPromises();

    expect(wrapper.text()).toContain("DOCUMENTO SUSTITUIDO — NO VIGENTE");
    expect(wrapper.text()).toContain("Historial de versiones registradas");
    expect(wrapper.text()).toContain("Relaciones normativas documentadas");
    expect(wrapper.text()).toContain("SUSTITUYE");
    expect(wrapper.text()).toContain("Consultar documento sucesor vigente");
    expect(wrapper.text()).toContain("estrictamente informativa");

    const results = await axe.run(wrapper.element, {
      rules: { "color-contrast": { enabled: false } },
    });
    wrapper.unmount();
    container.remove();
    expect(results.violations).toEqual([]);
  });
});
