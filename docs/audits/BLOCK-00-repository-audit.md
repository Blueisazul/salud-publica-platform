# Auditoría Técnica del Repositorio — BLOCK-00 (Fase F0)

- **Proyecto:** SANVIA
- **Repositorio:** [https://github.com/Blueisazul/salud-publica-platform](https://github.com/Blueisazul/salud-publica-platform)
- **Fase / Bloque:** F0 — `BLOCK-00: Repository Audit & Project Initialization`
- **Fecha de inspección:** 2026-12-01
- **Tipo:** Auditoría técnica inicial, identificación de riesgos y preparación documental (sin desarrollo de funcionalidades).
- **Nota de sanitización (`2026-12-03`):** Las rutas absolutas locales que exponían el nombre de usuario del equipo fueron neutralizadas mediante `[RUTA_LOCAL_REDACTADA]` sin alterar hashes, comandos ni hallazgos técnicos.

---

## 1. Veredicto ejecutivo

- **Veredicto de la inspección inicial:** `REQUIERE CORRECCIONES` *(resuelta parcialmente durante el cierre autorizado de BLOCK-00 mediante el clonado local y la creación de documentación base; quedan pendientes controles externos en GitHub y la definición de licencia `DEC-11`)*.
- **Verificación de hipótesis inicial:** Se **confirma mediante evidencia** que SANVIA parte efectivamente desde cero. El repositorio remoto solo contenía 2 commits y un archivo `README.md` de 9 bytes (`# SANVIA`).
- **Hallazgo crítico inicial corregido con autorización:** Al inicio de la auditoría, el directorio local `[RUTA_LOCAL_REDACTADA]/salud-publica-platform` estaba completamente vacío y no era un repositorio Git. Tras autorización expresa del usuario, se clonó el repositorio remoto conservando intactos `origin`, `main`, el historial (`2952dff` → `d48edbf`) y el título original `# SANVIA` en `README.md` (ampliado con presentación breve y enlaces documentales).

---

## 2. Evidencia de auditoría (`AUDIT-01` a `AUDIT-07`)

### AUDIT-01 — Identificación

| Campo | Estado antes del clonado (inspección inicial) | Estado tras clonado autorizado (cierre F0) |
| :--- | :--- | :--- |
| **Ruta local** | `[RUTA_LOCAL_REDACTADA]/salud-publica-platform` | `[RUTA_LOCAL_REDACTADA]/salud-publica-platform` |
| **Repositorio remoto** | `Blueisazul/salud-publica-platform` (GitHub, público) | `Blueisazul/salud-publica-platform` (GitHub, público) |
| **Remoto `origin`** | No configurado (no existía `.git/`) | `https://github.com/Blueisazul/salud-publica-platform.git` |
| **Rama activa** | Ninguna | `main` (rastreando `origin/main`) |
| **Otras ramas** | Ninguna en local ni en remoto | Ninguna (solo `main`) |
| **Commit `HEAD`** | Ninguno en local; remoto en `d48edbf2b52e23c2714cf3e3cc71e8cde8b3f42c` | `d48edbf2b52e23c2714cf3e3cc71e8cde8b3f42c` |
| **Estado de sincronización** | Desconectado / directorio vacío | Sincronizado con `origin/main` en historial; cambios documentales de F0 sin commitear |
| **Última actividad remota** | `pushed_at`: `2026-12-01T17:12:44Z` | `pushed_at`: `2026-12-01T17:12:44Z` |

### AUDIT-02 — Estructura existente antes de F0

**Estado previo al clonado (local):**
```text
[RUTA_LOCAL_REDACTADA]/salud-publica-platform/
└── (vacío: 0 archivos, 0 directorios, sin .git/)
```

**Estado real en repositorio remoto (`main` @ `d48edbf`):**
```text
salud-publica-platform/
└── README.md   (9 bytes en Git / "# SANVIA" — único archivo)
```

**Clasificación por categoría (estado inicial):**
- **Documentación:** 1 archivo mínimo (`README.md`, solo encabezado `# SANVIA`).
- **Código fuente, configuración, scripts, tests, recursos estáticos, datos, automatizaciones/CI, infraestructura, dependencias, archivos generados y archivos desconocidos/sensibles:** 0 archivos.

### AUDIT-03 — Tecnologías y entorno

Se diferencia estrictamente entre tecnologías usadas en el **repositorio** y herramientas instaladas en el **host local** (no se propone stack definitivo):

| Elemento | Ubicación | Evidencia | Clasificación |
| :--- | :--- | :--- | :--- |
| Markdown | Repositorio (`README.md`) | Archivo `README.md` en `main` | **Confirmada y utilizada** (uso mínimo) |
| Git / GitHub | Host (`2.49.0.windows.1`) y Remoto | Historial de 2 commits en `origin/main` | **Confirmada y utilizada** |
| GitHub CLI (`gh`) | Host (`2.106.0`) | Instalado; devuelve requerimiento de `gh auth login` | **Presente, pero sin uso demostrado** |
| Node.js / npm | Host (`v24.22.2` / `11.19.1`) | Binarios en `C:\Program Files\nodejs\` | **Presente, pero sin uso demostrado** |
| Python / pip | Host (`3.13.3` / `25.0.1`) | `C:\Python313\python.exe` y `py`; nota: `python3` apunta al alias de Microsoft Store | **Presente, pero sin uso demostrado** |
| Java | Host (`1.8.0_451`) | `java.exe` en Oracle Java 8 path | **Presente, pero sin uso demostrado** |
| Lenguajes, frameworks, BD, tests, contenedores y CI del proyecto | Repositorio | `language: null`, sin manifiestos ni código | **Ausente** |
| `docker`, `docker-compose`, `psql`, `sqlite3`, `tesseract`, `pnpm`, `yarn`, `uv`, `poetry`, `go`, `rustc`, `cargo` | Host | `Get-Command` no los encuentra | **No presentes en el host** |

**Sistema operativo del host:** Windows (`Microsoft Windows NT 10.0.26300.0`), PowerShell `5.1.26100.9818`.

### AUDIT-04 — Git

- **Historial verificado (2 commits, ambos con firma verificada en GitHub):**
  1. `2952dffb14329d4c529e1611c05bb021c20c47e0` (`2026-12-01T17:12:16Z`, Luis Miguel Santiago Caraz) — `Initial commit` (alta de `README.md` con `# salud-publica-platform`).
  2. `d48edbf2b52e23c2714cf3e3cc71e8cde8b3f42c` (`2026-12-01T17:12:43Z`, Luis Miguel Santiago Caraz) — `Rename project from 'salud-publica-platform' to 'SANVIA'` (cambio en `README.md` a `# SANVIA`).
- **Ramas:** Solo `main` (`protected: false`).
- **Tags / Releases / PRs / Issues:** `0` en todos los casos.
- **Archivos grandes:** Ninguno (`size: 1` KB en GitHub).
- **`.gitignore`:** Inexistente antes de F0 (creado durante el cierre documental autorizado de BLOCK-00).
- **Secretos expuestos en historial:** Ninguno detectado.
- **Configuración global observada:** `user.name = Blueisazul`; `init.defaultBranch` y `core.autocrlf` sin configurar globalmente.

### AUDIT-05 — Calidad técnica inicial

- No existe código fuente previo, por lo que no hay deuda técnica, duplicación, dependencias vulnerables ni manejo defectuoso de errores heredado.
- No existen pruebas automatizadas, linters ni flujos CI/CD (a definir en F2).
- La documentación previa era insuficiente (`README.md` de una línea), situación abordada con la línea base de F0.

### AUDIT-06 — Seguridad

- **Secretos / `.env` / credenciales:** 0 archivos o valores sensibles detectados en local o en el historial de Git.
- **Riesgos de postura de seguridad observados:**
  1. Repositorio **público** (`private: false`) sin `.gitignore` ni `SECURITY.md` previos (mitigación inicial aplicada en F0 mediante ambos archivos locales pendientes de commit por el propietario).
  2. Rama `main` **sin protección** en GitHub (`protected: false`, requiere configuración manual por el propietario en GitHub cuando decida hacerlo).
  3. **Sin licencia** declarada (`license: null`) en repositorio público (registrado como `DEC-11`, pendiente de investigación y autorización).

### AUDIT-07 — Adecuación a SANVIA

| Capacidad requerida por SANVIA | Capacidad existente hoy | Necesidad futura |
| :--- | :--- | :--- |
| Adquisición de información oficial | Ninguna | Inventario legal/técnico de fuentes (F1) y conectores trazables (F3) |
| Procesamiento documental y OCR | Ninguna | Evaluación OSS de OCR (F1) y pipeline con métricas de confianza (F3) |
| Gestión de fuentes y trazabilidad | Ninguna | Modelo canónico de linaje y vigencia (F2) e implementación (F3/F7) |
| Directorio de establecimientos sanitarios | Ninguna | Esquema de entidades oficiales (F2) y catálogo verificado (F4) |
| Georreferenciación | Ninguna | Estrategia de geocodificación y cartografía (F1/F2) e implementación (F4) |
| Biblioteca normativa | Ninguna | Gestión de vigencias/derogaciones y búsqueda (F2/F5) |
| Orientación ciudadana | Ninguna | Diseño accesible con límites no clínicos estrictos (F2/F6) |
| Administración y actualización | Ninguna | Flujos de validación humana, permisos y monitoreo de frescura (F2/F7) |

---

## 3. Hechos vs. hipótesis

- **Hechos verificados por comando/API:** Directorio local inicialmente vacío y sin `.git`; remoto público en `main` con 2 commits verificados (`2952dff`, `d48edbf`) y único archivo `README.md` (`# SANVIA`); `license: null`; `protected: false`; 0 secretos en historial; inventario real de binarios del host; clonado exitoso con historial preservado.
- **Hipótesis / aspectos aún no investigados (a resolver en F1/F2):** Jurisdicción exacta y listado de fuentes oficiales disponibles, licencias y permisos de redistribución de fuentes/mapas, calidad real de documentos PDF/escaneados, volumen de consultas esperado y arquitectura/stack más adecuados.

---

## 4. Auditoría de riesgos iniciales (10 dominios)

> **Advertencia:** Ningún riesgo legal, normativo, de privacidad ni de responsabilidad sanitaria queda resuelto por esta auditoría técnica automatizada. Todos requieren investigación formal en F1 y validación humana/especializada.

| Dominio | Riesgo | Prob. | Impacto | Evidencia / Base | Recomendación de mitigación |
| :--- | :--- | :---: | :---: | :--- | :--- |
| **Seguridad** | Exposición accidental de secretos o archivos locales en un repositorio público sin protección de rama. | Alta | Alto | Evidencia: `private: false`, `main` `protected: false`, sin `.gitignore` inicial. | Mantener `.gitignore` estricto y `SECURITY.md`; activar protección de rama y *secret scanning* en GitHub; prohibir secretos en el repositorio. |
| **Privacidad** | Recolección o almacenamiento no autorizado de datos personales o sensibles de salud (PII/PHI). | Media | Crítico | Dominio sanitario de SANVIA (riesgo estructural). | Diseñar por defecto sin almacenamiento de datos clínicos de usuarios; definir política de privacidad y minimización antes de F2/F6. |
| **Legalidad** | Ausencia de licencia del repositorio (`license: null`), licencias de fuentes oficiales/scraping y derechos sobre documentos/mapas. | Alta | Alto | Evidencia: `license: null` en GitHub; uso futuro de fuentes y cartografía externas. | Investigar y autorizar licencia (`DEC-11`); auditar términos de uso de cada fuente/mapa en F1; obtener validación legal antes de publicar. |
| **Calidad de información** | Publicación de datos desactualizados, incompletos o con errores de OCR (horarios, direcciones, normas derogadas). | Alta | Crítico | Fuentes heterogéneas y documentos potencialmente escaneados. | Exigir trazabilidad a fuente oficial, fecha de vigencia, umbrales de confianza OCR y revisión humana antes de publicar (`DEC-12`). |
| **Dependencia de fuentes externas** | Cambios de formato, caídas o bloqueos en portales o APIs oficiales. | Alta | Alto | Fuentes oficiales todavía no inventariadas ni evaluadas. | Priorizar fuentes abiertas/estructuradas en F1, desacoplar conectores y monitorear frescura/fallos (`DEC-05`, `DEC-14`). |
| **Mantenimiento** | Sobrecarga operativa para mantener conectores, OCR y catálogo normativo actualizado. | Media | Alto | Alcance funcional amplio (F3–F8) frente a etapa inicial. | Acotar un MVP realista en F2, automatizar alertas de caducidad en F7 y evitar dependencias frágiles. |
| **Infraestructura** | Costos imprevistos o falta de portabilidad frente a herramientas no disponibles hoy en el host (`docker`, BD, OCR). | Media | Medio | Evidencia: `docker`, `psql`, `sqlite3` y `tesseract` ausentes en el host; restricción contra servicios pagos no autorizados. | Evaluar requisitos de infraestructura y alternativas OSS autohospedables en F1/F2 (`DEC-04`). |
| **Escalabilidad** | Saturación en procesamiento OCR por lotes o ante picos de consulta ciudadana. | Media | Medio | Riesgo estructural de cargas documentales y acceso público. | Desacoplar procesamiento asíncrono de la capa de consulta y definir estrategia de indexación/caché en F2. |
| **Georreferenciación** | Ubicación incorrecta de establecimientos sanitarios en mapa por direcciones ambiguas o coordenadas no verificadas. | Alta | Crítico | Inconsistencia frecuente en direcciones oficiales y alto impacto ante urgencias. | Registrar fuente y nivel de precisión por coordenada; etiquetar ubicaciones no verificadas y exigir validación en centros críticos (`DEC-07`, `DEC-08`). |
| **Responsabilidad sanitaria** | Interpretación de la orientación ciudadana o asistencia futura como diagnóstico o recomendación médica. | Media | Crítico | Riesgo inherente a F6 (orientación ciudadana) y F8 (IA asistida). | Mantener límites editoriales no clínicos en [PROJECT_CONTEXT.md](../../PROJECT_CONTEXT.md), descargos visibles y derivación a canales oficiales/emergencias. |

---

## 5. Propuesta de estructura del repositorio (`DELIVERABLE-06`)

Estructura adoptada en F0 (sin directorios de código vacíos prematuros; las carpetas de código/pruebas/infraestructura se crearán a partir de F2/F3 tras aprobar los ADRs):

```text
salud-publica-platform/
├── .git/                                  # Vínculo con origin/main e historial preservado
├── .gitignore                             # Reglas base agnósticas de stack (SO, IDE, .env, claves)
├── README.md                              # Conserva "# SANVIA" + presentación breve y enlaces documentales
├── PROJECT_CONTEXT.md                     # Identidad, visión, límites y principios
├── ROADMAP.md                             # Fases F0–F9 con dependencias y criterios
├── ARCHITECTURE.md                        # Línea base arquitectónica sin stack prematuro
├── CHANGELOG.md                           # Registro de evolución documental y del proyecto
├── CONTRIBUTING.md                        # Normas de trabajo, bloques y revisión
├── SECURITY.md                            # Política inicial de seguridad y secretos
└── docs/
    ├── audits/
    │   └── BLOCK-00-repository-audit.md   # Este informe de auditoría
    └── decisions/
        └── decision-register.md           # Registro de decisiones abiertas (DEC-01 a DEC-14)
```

---

## 6. Comandos de verificación ejecutados en BLOCK-00

1. Inspección inicial de solo lectura (antes del clonado): `Get-Location`, `git --version`, `git rev-parse --show-toplevel`, `git status -uall --ignored`, `git branch -a -vv`, `git remote -v`, `git log`, `Get-ChildItem -Force`, `cmd /c "dir /a"`, `Test-Path "[RUTA_LOCAL_REDACTADA]\.git"`.
2. Inspección remota de solo lectura: `git ls-remote https://github.com/Blueisazul/salud-publica-platform.git`, consultas GET a la API pública de GitHub (`/repos/...`, `/branches`, `/commits`, `/git/trees/main?recursive=1`, `/contents/README.md`, `/tags`, `/releases`, `/pulls?state=all`, `/issues?state=all`), `gh --version`.
3. Inventario de entorno local (solo lectura): consulta de versión de OS/PowerShell, `Get-Command` sobre runtimes/herramientas comunes y `git config --global --get` sobre claves no sensibles (`user.name`, `init.defaultBranch`, `core.autocrlf`).
4. Clonado autorizado y verificación posterior: `git clone https://github.com/Blueisazul/salud-publica-platform.git .`, `git remote -v`, `git branch -a -vv`, `git status -sb`, `git log --all --oneline --decorate`, y validación de `README.md`.

---

## 7. Recomendación del siguiente bloque (`DELIVERABLE-07`)

Tras la revisión y confirmación de cierre de **F0 (`BLOCK-00`)**, se recomienda ejecutar **`F1 — BLOCK-01: Investigación de Fuentes Oficiales, Soluciones OSS y Viabilidad`** (ver detalles en [ROADMAP.md](../../ROADMAP.md) y [decision-register.md](../decisions/decision-register.md)), con los siguientes objetivos:

1. Confirmar el alcance geográfico/jurisdiccional inicial de SANVIA e inventariar las fuentes oficiales de establecimientos sanitarios y normativa.
2. Evaluar con evidencia los formatos, frecuencia de actualización, términos de uso y licencias de cada fuente.
3. Comparar alternativas *open-source* (sin servicios pagos obligatorios) para ingesta, OCR, georreferenciación, cartografía, búsqueda y almacenamiento.
4. Preparar insumos objetivos para formalizar los ADRs de `DEC-01` a `DEC-14` en **F2**, sin implementar funcionalidades todavía.
