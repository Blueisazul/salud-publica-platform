export type BadgeVariant = "success" | "warning" | "error" | "unverified" | "info";

export interface ConfidencePresentation {
  label: string;
  description: string;
  icon: string;
  variant: BadgeVariant;
}

export function getConfidencePresentation(
  confidenceState: string,
  isMappable: boolean,
): ConfidencePresentation {
  switch (confidenceState) {
    case "VERIFICADA_MANUALMENTE":
      return {
        label: "Ubicación verificada manualmente",
        description: "Coordenada revisada y corroborada mediante control editorial humano.",
        icon: "✓",
        variant: "success",
      };
    case "COINCIDENTE_CON_DISTRITO":
      return {
        label: "Ubicación corroborada con distrito",
        description: "Coordenada oficial RENIPRESS coincidente con el límite distrital referencial IGN.",
        icon: "✓",
        variant: "success",
      };
    case "DECLARADA_EN_PERU":
      return {
        label: "Ubicación no corroborada — sin pin en mapa",
        description:
          "Coordenada oficial dentro del Perú aún sin corroboración distrital; no se muestra como ubicación verificada en el mapa.",
        icon: "!",
        variant: "warning",
      };
    case "INCONSISTENCIA_TERRITORIAL":
      return {
        label: "Inconsistencia territorial — ver dirección",
        description:
          "La coordenada oficial no coincide con el distrito declarado. Se oculta del mapa.",
        icon: "⚠",
        variant: "unverified",
      };
    case "CLUSTERING_ANOMALO":
      return {
        label: "Coordenada observada — ver dirección",
        description:
          "La coordenada pertenece a un clúster anómalo detectado en control de calidad y se excluye del mapa.",
        icon: "⚠",
        variant: "unverified",
      };
    case "COORDENADA_INVALIDA":
      return {
        label: "Coordenada inválida — ver dirección",
        description: "El registro oficial presenta una coordenada inválida; se excluye del mapa.",
        icon: "✕",
        variant: "error",
      };
    case "SIN_COORDENADAS":
    default:
      return {
        label: isMappable
          ? "Ubicación disponible"
          : "Sin ubicación en mapa — ver dirección",
        description:
          "El establecimiento está activo en RENIPRESS pero no cuenta con coordenadas mapeables.",
        icon: "i",
        variant: "unverified",
      };
  }
}

export function formatSectorLabel(sector: string): string {
  switch (sector) {
    case "PUBLICO":
      return "Público";
    case "PRIVADO":
      return "Privado";
    case "MIXTO":
      return "Mixto";
    default:
      return sector || "No especificado";
  }
}

export function formatIsoDate(iso: string | null | undefined): string {
  if (!iso) return "No registrada";
  const datePart = iso.slice(0, 10);
  return /^\d{4}-\d{2}-\d{2}$/.test(datePart) ? datePart : iso;
}
