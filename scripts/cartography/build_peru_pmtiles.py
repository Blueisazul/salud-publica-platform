#!/usr/bin/env python3
"""Reproducible generator and validator for SANVIA's compact `peru.pmtiles` (<25 MiB).

Architecture & governance compliance:
- ADR-10: MapLibre GL JS + PMTiles + @protomaps/basemaps over OSM (ODbL 1.0).
- ADR-08: Strict <25 MiB size limit compatible with Cloudflare Pages static assets (US$0).
- License hygiene: Keeps OSM (ODbL 1.0) basemap strictly separated from RENIPRESS/IGN
  (ODC-By 1.0) to avoid Share-Alike derivative contamination.
- Output artifact (`*.pmtiles`) is written outside Git (`backend/var/cartography/`).
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import pathlib
import shutil
import subprocess
import sys
import urllib.request
import zipfile
from typing import Any

MAX_SIZE_BYTES = 25 * 1024 * 1024  # 26,214,400 bytes (25 MiB hard cap per ADR-08 / ADR-10)

# Full Peru national extent in EPSG:4326 covering 100% of the 1,891 IGN districts + coastal buffer.
DEFAULT_PERU_BBOX = "-81.4,-18.4,-68.6,0.05"
IGN_PERU_REQUIRED_BOUNDS = (-81.33, -18.35, -68.65, -0.04)

DEFAULT_BUILD_KEY = "20261215.pmtiles"
DEFAULT_BUILD_BASE_URL = "https://build.protomaps.com"
DEFAULT_BUILD_METADATA_URL = "https://build-metadata.protomaps.dev/builds.json"

GO_PMTILES_VERSION = "1.31.2"
GO_PMTILES_WIN_X64_URL = (
    f"https://github.com/protomaps/go-pmtiles/releases/download/v{GO_PMTILES_VERSION}/"
    f"go-pmtiles_{GO_PMTILES_VERSION}_Windows_x86_64.zip"
)
GO_PMTILES_WIN_X64_ZIP_SHA256 = (
    "a658baa4d7e55020aef6ca17bd9ff9faa1582671266b36f58c52db0ac8e785a1"
)
GO_PMTILES_WIN_X64_EXE_SHA256 = (
    "5d6fe5b31e5626fe894c150456558100faa0ff6b6346af7a3158d503741d13db"
)

REQUIRED_BASEMAP_LAYERS = {"earth", "water", "boundaries", "roads", "places"}
FORBIDDEN_LAYER_KEYWORDS = ("renipress", "ipress", "patient", "personal", "sanvia_private")


def sha256_file(path: pathlib.Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def ensure_pmtiles_binary(explicit_bin: str | None, tools_dir: pathlib.Path) -> pathlib.Path:
    if explicit_bin:
        candidate = pathlib.Path(explicit_bin)
        if not candidate.exists():
            raise FileNotFoundError(f"Specified pmtiles binary not found: {candidate}")
        return candidate

    in_path = shutil.which("pmtiles")
    if in_path:
        return pathlib.Path(in_path)

    exe_name = "pmtiles.exe" if sys.platform == "win32" else "pmtiles"
    local_bin = tools_dir / exe_name
    if local_bin.exists():
        if sys.platform == "win32":
            cached_sha = sha256_file(local_bin)
            if cached_sha != GO_PMTILES_WIN_X64_EXE_SHA256:
                raise RuntimeError(
                    f"Cached pmtiles.exe SHA-256 mismatch: expected {GO_PMTILES_WIN_X64_EXE_SHA256}, got {cached_sha}"
                )
        return local_bin

    if sys.platform != "win32":
        raise RuntimeError(
            "pmtiles CLI not found in PATH. Install protomaps/go-pmtiles v"
            f"{GO_PMTILES_VERSION} (BSD-3-Clause) and pass --pmtiles-bin."
        )

    tools_dir.mkdir(parents=True, exist_ok=True)
    zip_tmp = tools_dir / f"go-pmtiles_{GO_PMTILES_VERSION}_Windows_x86_64.zip.tmp"
    exe_tmp = tools_dir / f"{exe_name}.tmp"
    try:
        req = urllib.request.Request(
            GO_PMTILES_WIN_X64_URL,
            headers={"User-Agent": "SANVIA-Cartography/0.1 (+https://github.com/Blueisazul/salud-publica-platform)"},
        )
        with urllib.request.urlopen(req, timeout=60) as resp:
            zip_tmp.write_bytes(resp.read())

        zip_sha = sha256_file(zip_tmp)
        if zip_sha != GO_PMTILES_WIN_X64_ZIP_SHA256:
            raise RuntimeError(
                f"go-pmtiles ZIP SHA-256 mismatch: expected {GO_PMTILES_WIN_X64_ZIP_SHA256}, got {zip_sha}"
            )

        extracted = False
        with zipfile.ZipFile(zip_tmp) as zf:
            for member in zf.namelist():
                if member.endswith("pmtiles.exe"):
                    exe_tmp.write_bytes(zf.read(member))
                    extracted = True
                    break
        if not extracted:
            raise RuntimeError("pmtiles.exe not found inside downloaded go-pmtiles archive.")

        exe_sha = sha256_file(exe_tmp)
        if exe_sha != GO_PMTILES_WIN_X64_EXE_SHA256:
            raise RuntimeError(
                f"pmtiles.exe SHA-256 mismatch: expected {GO_PMTILES_WIN_X64_EXE_SHA256}, got {exe_sha}"
            )
        os.replace(exe_tmp, local_bin)
    finally:
        zip_tmp.unlink(missing_ok=True)
        exe_tmp.unlink(missing_ok=True)
    return local_bin


def run_cmd(cmd: list[str]) -> subprocess.CompletedProcess[str]:
    proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if proc.returncode != 0:
        raise RuntimeError(
            f"Command failed (exit {proc.returncode}): {' '.join(cmd)}\n"
            f"STDOUT:\n{proc.stdout}\nSTDERR:\n{proc.stderr}"
        )
    return proc


def fetch_build_record(build_key: str) -> dict[str, Any] | None:
    try:
        req = urllib.request.Request(
            DEFAULT_BUILD_METADATA_URL,
            headers={"User-Agent": "SANVIA-Cartography/0.1 (+https://github.com/Blueisazul/salud-publica-platform)"},
        )
        with urllib.request.urlopen(req, timeout=20) as resp:
            builds = json.loads(resp.read().decode("utf-8"))
        for entry in builds:
            if entry.get("key") == build_key:
                return entry
    except Exception:
        return None
    return None


def validate_pmtiles(pmtiles_bin: pathlib.Path, archive_path: pathlib.Path, expected_maxzoom: int) -> dict[str, Any]:
    if not archive_path.exists():
        raise FileNotFoundError(f"PMTiles archive not found: {archive_path}")

    size_bytes = archive_path.stat().st_size
    size_mib = size_bytes / (1024 * 1024)
    if size_bytes <= 0:
        raise ValueError("PMTiles archive is empty (0 bytes).")
    if size_bytes >= MAX_SIZE_BYTES:
        raise ValueError(
            f"PMTiles size limit exceeded: {size_bytes} bytes ({size_mib:.2f} MiB) >= 25 MiB ({MAX_SIZE_BYTES} bytes)."
        )

    verify_proc = run_cmd([str(pmtiles_bin), "verify", str(archive_path)])
    header = json.loads(run_cmd([str(pmtiles_bin), "show", str(archive_path), "--header-json"]).stdout)
    metadata = json.loads(run_cmd([str(pmtiles_bin), "show", str(archive_path), "--metadata"]).stdout)

    if header.get("tile_type") != "mvt":
        raise ValueError(f"Expected tile_type 'mvt', got {header.get('tile_type')!r}")
    if header.get("tile_compression") != "gzip":
        raise ValueError(f"Expected tile_compression 'gzip', got {header.get('tile_compression')!r}")
    if header.get("minzoom") != 0:
        raise ValueError(f"Expected minzoom 0, got {header.get('minzoom')!r}")
    if header.get("maxzoom") != expected_maxzoom:
        raise ValueError(f"Expected maxzoom {expected_maxzoom}, got {header.get('maxzoom')!r}")

    bounds = header.get("bounds")
    if not isinstance(bounds, list) or len(bounds) != 4:
        raise ValueError(f"Invalid header bounds: {bounds!r}")
    min_lon, min_lat, max_lon, max_lat = bounds
    req_min_lon, req_min_lat, req_max_lon, req_max_lat = IGN_PERU_REQUIRED_BOUNDS
    if not (
        min_lon <= req_min_lon
        and min_lat <= req_min_lat
        and max_lon >= req_max_lon
        and max_lat >= req_max_lat
    ):
        raise ValueError(
            f"Archive bounds {bounds} do not fully cover Peru IGN extent {list(IGN_PERU_REQUIRED_BOUNDS)}"
        )

    vector_layers = metadata.get("vector_layers", [])
    layer_ids = {layer.get("id", "") for layer in vector_layers if isinstance(layer, dict)}
    missing_layers = sorted(REQUIRED_BASEMAP_LAYERS - layer_ids)
    if missing_layers:
        raise ValueError(f"Missing required Protomaps basemap layers: {missing_layers}")

    forbidden_found = [
        lid for lid in sorted(layer_ids)
        if any(kw in lid.lower() for kw in FORBIDDEN_LAYER_KEYWORDS)
    ]
    if forbidden_found:
        raise ValueError(f"Unauthorized layers detected in basemap PMTiles: {forbidden_found}")

    attribution = str(metadata.get("attribution", ""))
    if "openstreetmap" not in attribution.lower():
        raise ValueError(f"Missing OpenStreetMap attribution in PMTiles metadata: {attribution!r}")

    archive_sha256 = sha256_file(archive_path)

    return {
        "verified": True,
        "verify_output": (verify_proc.stdout.strip() or verify_proc.stderr.strip() or "OK"),
        "size_bytes": size_bytes,
        "size_mib": round(size_mib, 4),
        "limit_mib": 25.0,
        "margin_mib": round(25.0 - size_mib, 4),
        "sha256": archive_sha256,
        "header": header,
        "layers": sorted(layer_ids),
        "layer_count": len(layer_ids),
        "attribution": attribution,
        "peru_ign_bounds_covered": True,
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Generate and validate SANVIA's compact peru.pmtiles (<25 MiB, ADR-10)."
    )
    parser.add_argument("--build-key", default=DEFAULT_BUILD_KEY, help="Protomaps build filename (e.g. 20261215.pmtiles)")
    parser.add_argument("--bbox", default=DEFAULT_PERU_BBOX, help="Bounding box min_lon,min_lat,max_lon,max_lat in EPSG:4326")
    parser.add_argument("--maxzoom", type=int, default=10, help="Maximum zoom level (default: 10, strictly <25 MiB)")
    parser.add_argument("--output", default="backend/var/cartography/peru.pmtiles", help="Output PMTiles path (outside Git)")
    parser.add_argument("--tools-dir", default="backend/var/cartography/tools", help="Directory for local pmtiles CLI binary")
    parser.add_argument("--pmtiles-bin", default=None, help="Optional explicit path to pmtiles CLI binary")
    parser.add_argument("--validate-only", action="store_true", help="Validate an existing PMTiles file without extracting")
    args = parser.parse_args()

    if not (0 <= args.maxzoom <= 15):
        raise ValueError(f"--maxzoom must be between 0 and 15, got {args.maxzoom}")

    output_path = pathlib.Path(args.output)
    tools_dir = pathlib.Path(args.tools_dir)
    pmtiles_bin = ensure_pmtiles_binary(args.pmtiles_bin, tools_dir)

    version_str = run_cmd([str(pmtiles_bin), "version"]).stdout.strip()
    source_url = f"{DEFAULT_BUILD_BASE_URL}/{args.build_key}"
    provenance_path = output_path.with_suffix(".pmtiles.provenance.json")

    if args.validate_only:
        validation = validate_pmtiles(pmtiles_bin, output_path, expected_maxzoom=args.maxzoom)
    else:
        build_record = fetch_build_record(args.build_key)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        tmp_output = output_path.with_name(output_path.name + ".tmp")
        tmp_provenance = provenance_path.with_name(provenance_path.name + ".tmp")
        try:
            proc = run_cmd([
                str(pmtiles_bin),
                "extract",
                source_url,
                str(tmp_output),
                f"--bbox={args.bbox}",
                f"--maxzoom={args.maxzoom}",
                "--overfetch=0.05",
            ])
            extract_log = (proc.stdout + "\n" + proc.stderr).strip()
            validation = validate_pmtiles(pmtiles_bin, tmp_output, expected_maxzoom=args.maxzoom)

            provenance = {
                "artifact": str(output_path.as_posix()),
                "generated_at_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
                "adr_references": ["ADR-08", "ADR-10"],
                "source": {
                    "provider": "Protomaps OpenStreetMap Basemaps Builds",
                    "source_url": source_url,
                    "build_key": args.build_key,
                    "build_metadata": build_record,
                    "data_licenses": [
                        "OpenStreetMap contributors — ODbL 1.0 (https://opendatacommons.org/licenses/odbl/1-0/)",
                        "Natural Earth — Public Domain",
                        "Who's On First — CC0 / CC-BY",
                    ],
                    "required_attribution": "© OpenStreetMap contributors (ODbL 1.0) · Protomaps & Who's On First (CC0 / CC-BY)",
                    "license_separation_note": (
                        "Architectural risk mitigation: pure OSM/Protomaps basemap only; RENIPRESS (ODC-By 1.0) "
                        "and IGN (ODC-By 1.0) remain strictly separate layers without coordinate derivation."
                    ),
                },
                "extraction": {
                    "tool": version_str,
                    "tool_license": "BSD-3-Clause (protomaps/go-pmtiles)",
                    "tool_sha256": sha256_file(pmtiles_bin),
                    "crs": "EPSG:4326 (bounds) / EPSG:3857 (Web Mercator MVT tiles)",
                    "bbox": args.bbox,
                    "minzoom": 0,
                    "maxzoom": args.maxzoom,
                    "extract_log": extract_log,
                },
                "validation": validation,
            }

            tmp_provenance.write_text(json.dumps(provenance, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
            os.replace(tmp_output, output_path)
            os.replace(tmp_provenance, provenance_path)
        finally:
            tmp_output.unlink(missing_ok=True)
            tmp_provenance.unlink(missing_ok=True)

    print(json.dumps({
        "output": str(output_path.as_posix()),
        "provenance": str(provenance_path.as_posix()),
        "validate_only": args.validate_only,
        "size_bytes": validation["size_bytes"],
        "size_mib": validation["size_mib"],
        "margin_mib": validation["margin_mib"],
        "sha256": validation["sha256"],
        "minzoom": validation["header"]["minzoom"],
        "maxzoom": validation["header"]["maxzoom"],
        "bounds": validation["header"]["bounds"],
        "layer_count": validation["layer_count"],
        "layers": validation["layers"],
        "verified": validation["verified"],
    }, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
