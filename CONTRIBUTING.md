# Guía de Contribución — SANVIA

> **Estado:** Actualizada el `2026-12-09` tras el cierre de F3 (`COMPLETADA Y VERIFICADA`, `ADR-01`–`ADR-11` aprobados); conserva las normas fundacionales establecidas en Fase F0 (`BLOCK-00`).
> **Licencia del proyecto (`DEC-11` aprobada):** El código fuente de SANVIA se publica bajo **Apache License 2.0 (`Apache-2.0`)**, formalizada en [LICENSE](./LICENSE) y aprobada en [docs/decisions/ADR-01-software-license.md](./docs/decisions/ADR-01-software-license.md). Las contribuciones de código quedan sujetas a los términos de `Apache-2.0` (Sec. 5); los conjuntos de datos oficiales (`ODC-By`/`ODbL`), documentos normativos (`D.L. N.° 822`) y servicios externos conservan sus propias licencias y restricciones.

## 1. Antes de contribuir

Revisa primero la documentación fundacional para entender los límites, principios y estado actual del proyecto:

1. [PROJECT_CONTEXT.md](./PROJECT_CONTEXT.md) — Identidad, alcance, límites no clínicos y principios rectores.
2. [ROADMAP.md](./ROADMAP.md) — Fases F0–F9, dependencias y criterios de aceptación.
3. [ARCHITECTURE.md](./ARCHITECTURE.md) — Arquitectura aprobada del MVP (`ADR-01`–`ADR-11`) y estado técnico verificado tras el cierre de F3 (sin producto público ni servicios desplegados).
4. [docs/decisions/decision-register.md](./docs/decisions/decision-register.md) — Registro de decisiones `DEC-01`–`DEC-14` (`13` aprobadas con ADR; `DEC-06` pospuesta).
5. [SECURITY.md](./SECURITY.md) — Reglas obligatorias sobre secretos y privacidad.

## 2. Forma de trabajo por fases y bloques

- SANVIA avanza de forma ordenada por fases (**F0 a F9**) y bloques con alcance y criterios de aceptación explícitos.
- **No implementar funcionalidades fuera de la fase autorizada.**
- **No elegir ni introducir tecnologías críticas por intuición:** toda decisión relevante (`DEC-01` a `DEC-14`) debe respaldarse con investigación (F1) y registrarse mediante un *Architecture Decision Record* (ADR) en `docs/decisions/`.
- **Diferenciar hechos de hipótesis:** toda documentación, auditoría o investigación debe respaldarse con evidencia verificable.

## 3. Higiene de Git y calidad de cambios

- Trabajar en cambios pequeños, enfocados y fáciles de revisar; evitar mezclar cambios de alcance distinto.
- No ejecutar operaciones destructivas sobre historial compartido (`git reset --hard`, `git push --force`) ni eliminar trabajo previo sin autorización explícita.
- Verificar antes de cualquier commit que:
  - No haya secretos, credenciales ni datos personales/clínicos (ver [SECURITY.md](./SECURITY.md)).
  - Los enlaces internos entre documentos Markdown sean válidos y consistentes.
  - Los cambios relevantes se reflejen en [CHANGELOG.md](./CHANGELOG.md).

## 4. Documentación y rigor editorial

- Mantener claridad y precisión técnica en español (idioma base de la documentación del proyecto).
- No inventar porcentajes de avance, fechas comprometidas ni resultados de pruebas no ejecutadas.
- Respetar estrictamente los límites de responsabilidad sanitaria definidos en [PROJECT_CONTEXT.md](./PROJECT_CONTEXT.md): SANVIA no ofrece diagnóstico ni consejo médico.
