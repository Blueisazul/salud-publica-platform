"""Cliente HTTP cortes y resiliente para conectores SANVIA (ADR-09).

Implementa:
- User-Agent identificable de SANVIA.
- Timeout acotado (por defecto 20 s, rango [1, 30] s).
- Reintentos limitados (max. 3) con backoff exponencial + jitter solo en 429, 5xx y timeout.
- Concurrencia maxima de 1 solicitud simultanea por dominio.
- Verificacion de robots.txt y Crawl-delay (>= 5 s obligatorio en gob.pe / *.gob.pe).
- Cabeceras condicionales If-None-Match (ETag) e If-Modified-Since (Last-Modified) con soporte 304.
- Calculo de SHA-256 del cuerpo recibido.
"""

from __future__ import annotations

import hashlib
import random
import re
import threading
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Iterable
from urllib.parse import urlparse
from urllib.robotparser import RobotFileParser

import httpx

from .base import compute_sha256

DEFAULT_USER_AGENT = "SANVIA-Bot/0.1 (+https://github.com/Blueisazul/salud-publica-platform)"
GOB_PE_MIN_DELAY_SECONDS = 5.0
RETRYABLE_STATUS_CODES = {429, 500, 502, 503, 504}


class RobotsDisallowedError(PermissionError):
    """Lanzado cuando robots.txt prohibe consultar la URL solicitada."""


class DisallowedDomainError(PermissionError):
    """Lanzado cuando la URL inicial o de redireccion sale de los dominios autorizados."""


class IncompleteDownloadError(IOError):
    """Lanzado cuando una descarga streaming se interrumpe antes de completar Content-Length."""


@dataclass(frozen=True)
class HttpFetchResult:
    url: str
    status_code: int
    content: bytes
    sha256: str
    etag: str
    last_modified: str
    content_type: str
    not_modified: bool
    attempts: int
    original_url: str = ""
    size_bytes: int = 0


class PoliteHttpClient:
    """Wrapper sobre httpx.Client que cumple las salvaguardas de ADR-09."""

    def __init__(
        self,
        *,
        user_agent: str = DEFAULT_USER_AGENT,
        timeout_seconds: float = 20.0,
        max_retries: int = 3,
        base_backoff_seconds: float = 0.5,
        default_min_delay_seconds: float = 1.0,
        respect_robots_txt: bool = True,
        allowed_domains: Iterable[str] | None = None,
        require_https: bool = False,
        max_redirects: int = 5,
        transport: httpx.BaseTransport | None = None,
        sleep_fn: Callable[[float], None] = time.sleep,
        time_fn: Callable[[], float] = time.monotonic,
        jitter_fn: Callable[[float, float], float] = random.uniform,
    ) -> None:
        if not (1.0 <= timeout_seconds <= 30.0):
            raise ValueError("timeout_seconds debe estar acotado entre 1.0 y 30.0 segundos.")
        if not (0 <= max_retries <= 3):
            raise ValueError("max_retries debe estar entre 0 y 3 conforme a ADR-09.")

        self.user_agent = user_agent
        self.timeout_seconds = timeout_seconds
        self.max_retries = max_retries
        self.base_backoff_seconds = base_backoff_seconds
        self.default_min_delay_seconds = default_min_delay_seconds
        self.respect_robots_txt = respect_robots_txt
        self.allowed_domains: frozenset[str] | None = (
            frozenset(d.lower().strip() for d in allowed_domains if d.strip())
            if allowed_domains is not None
            else None
        )
        self.require_https = require_https
        self.max_redirects = max_redirects
        self._sleep = sleep_fn
        self._now = time_fn
        self._jitter = jitter_fn

        self._client = httpx.Client(
            timeout=httpx.Timeout(timeout_seconds),
            headers={"User-Agent": user_agent},
            follow_redirects=True,
            max_redirects=max_redirects,
            event_hooks={"request": [self._on_request_validate]},
            transport=transport,
        )
        self._domain_locks: dict[str, threading.Lock] = {}
        self._locks_guard = threading.Lock()
        self._last_request_at: dict[str, float] = {}
        self._robots_cache: dict[str, tuple[RobotFileParser, float | None, list[re.Pattern[str]]]] = {}

    def close(self) -> None:
        self._client.close()

    def __enter__(self) -> PoliteHttpClient:
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        self.close()

    @staticmethod
    def _normalize_domain(url: str) -> str:
        parsed = urlparse(url)
        if parsed.scheme.lower() not in {"http", "https"} or not parsed.netloc:
            raise ValueError(f"URL invalida o esquema no permitido: {url}")
        return parsed.netloc.lower()

    @staticmethod
    def _compile_wildcard_disallows(robots_text: str, user_agent: str) -> list[re.Pattern[str]]:
        """Compila directivas Disallow con comodines '*' (p. ej. /*?sheet=) omitidas por urllib.robotparser."""
        ua_lower = user_agent.lower()
        active = False
        patterns: list[re.Pattern[str]] = []
        for raw_line in robots_text.splitlines():
            line = raw_line.split("#", 1)[0].strip()
            if not line or ":" not in line:
                continue
            key, val = [part.strip() for part in line.split(":", 1)]
            key_lower = key.lower()
            if key_lower == "user-agent":
                target = val.lower()
                active = target == "*" or target in ua_lower
            elif key_lower == "disallow" and active and "*" in val:
                regex = "^" + re.escape(val).replace(r"\*", ".*")
                patterns.append(re.compile(regex))
        return patterns

    @staticmethod
    def _matches_wildcard_disallow(url: str, patterns: list[re.Pattern[str]]) -> bool:
        if not patterns:
            return False
        parsed = urlparse(url)
        target = parsed.path + (f"?{parsed.query}" if parsed.query else "")
        return any(pat.search(target) for pat in patterns)

    def _on_request_validate(self, request: httpx.Request) -> None:
        """Valida dominio, HTTPS y robots.txt antes de cada solicitud (incluyendo redirecciones)."""
        url_str = str(request.url)
        domain = self._validate_target_url(url_str)
        if self.respect_robots_txt and request.url.path != "/robots.txt":
            cached = self._robots_cache.get(domain)
            if cached is not None:
                parser, _, wildcards = cached
                if not parser.can_fetch(self.user_agent, url_str) or self._matches_wildcard_disallow(
                    url_str, wildcards
                ):
                    raise RobotsDisallowedError(
                        f"Redireccion bloqueada por robots.txt para {self.user_agent}: {url_str}"
                    )

    def _validate_target_url(self, url: str) -> str:
        """Valida esquema, HTTPS obligatorio (si aplica) y lista blanca de dominios."""
        parsed = urlparse(url)
        scheme = parsed.scheme.lower()
        if scheme not in {"http", "https"} or not parsed.netloc:
            raise ValueError(f"URL invalida o esquema no permitido: {url}")
        if self.require_https and scheme != "https":
            raise DisallowedDomainError(f"Se requiere HTTPS para acceder a la fuente: {url}")
        domain = parsed.netloc.lower()
        host = domain.split(":")[0]
        if self.allowed_domains is not None and host not in self.allowed_domains:
            raise DisallowedDomainError(
                f"Dominio no autorizado '{host}' para {url}. Permitidos: {sorted(self.allowed_domains)}"
            )
        return domain

    @staticmethod
    def _is_gob_pe(domain: str) -> bool:
        host = domain.split(":")[0]
        return host == "gob.pe" or host.endswith(".gob.pe")

    def _get_domain_lock(self, domain: str) -> threading.Lock:
        with self._locks_guard:
            if domain not in self._domain_locks:
                self._domain_locks[domain] = threading.Lock()
            return self._domain_locks[domain]

    def _check_robots(self, url: str, domain: str) -> float:
        """Verifica robots.txt y retorna el retardo minimo efectivo en segundos."""
        min_delay = self.default_min_delay_seconds
        if self._is_gob_pe(domain):
            min_delay = max(min_delay, GOB_PE_MIN_DELAY_SECONDS)

        if not self.respect_robots_txt:
            return min_delay

        if domain not in self._robots_cache:
            parsed = urlparse(url)
            robots_url = f"{parsed.scheme}://{domain}/robots.txt"
            parser = RobotFileParser()
            parser.set_url(robots_url)
            crawl_delay: float | None = None
            wildcards: list[re.Pattern[str]] = []
            try:
                resp = self._client.get(robots_url)
                if resp.status_code == 200:
                    parser.parse(resp.text.splitlines())
                    wildcards = self._compile_wildcard_disallows(resp.text, self.user_agent)
                    cd = parser.crawl_delay(self.user_agent) or parser.crawl_delay("*")
                    if cd is not None:
                        crawl_delay = float(cd)
                elif resp.status_code in {401, 403}:
                    parser.disallow_all = True
                else:
                    parser.allow_all = True
            except httpx.HTTPError:
                # Ante fallo de lectura de robots.txt se detiene por prudencia (ADR-09)
                parser.disallow_all = True
            self._robots_cache[domain] = (parser, crawl_delay, wildcards)

        parser, crawl_delay, wildcards = self._robots_cache[domain]
        if not parser.can_fetch(self.user_agent, url) or self._matches_wildcard_disallow(
            url, wildcards
        ):
            raise RobotsDisallowedError(
                f"Acceso bloqueado por robots.txt para {self.user_agent}: {url}"
            )

        if crawl_delay is not None:
            min_delay = max(min_delay, crawl_delay)
        return min_delay

    def _enforce_rate_limit(self, domain: str, min_delay: float) -> None:
        last_ts = self._last_request_at.get(domain)
        if last_ts is not None:
            elapsed = self._now() - last_ts
            remaining = min_delay - elapsed
            if remaining > 0:
                self._sleep(remaining)

    def get(
        self,
        url: str,
        *,
        etag: str = "",
        last_modified: str = "",
    ) -> HttpFetchResult:
        """Ejecuta GET respetando concurrencia 1/dominio, robots.txt, reintentos y 304."""
        domain = self._validate_target_url(url)
        lock = self._get_domain_lock(domain)

        headers: dict[str, str] = {"User-Agent": self.user_agent}
        if etag:
            headers["If-None-Match"] = etag
        if last_modified:
            headers["If-Modified-Since"] = last_modified

        with lock:
            min_delay = self._check_robots(url, domain)
            attempts = 0
            last_exc: Exception | None = None

            while attempts <= self.max_retries:
                attempts += 1
                self._enforce_rate_limit(domain, min_delay)
                try:
                    response = self._client.get(url, headers=headers)
                    self._last_request_at[domain] = self._now()
                    final_url = str(response.url)
                    self._validate_target_url(final_url)

                    if response.status_code == 304:
                        return HttpFetchResult(
                            url=final_url,
                            original_url=url,
                            status_code=304,
                            content=b"",
                            sha256="",
                            etag=response.headers.get("ETag", etag),
                            last_modified=response.headers.get("Last-Modified", last_modified),
                            content_type=response.headers.get("Content-Type", ""),
                            not_modified=True,
                            attempts=attempts,
                            size_bytes=0,
                        )

                    if response.status_code in RETRYABLE_STATUS_CODES:
                        if attempts <= self.max_retries:
                            backoff = self.base_backoff_seconds * (2 ** (attempts - 1))
                            jitter = self._jitter(0.0, backoff * 0.5)
                            self._sleep(backoff + jitter)
                            continue
                        response.raise_for_status()

                    response.raise_for_status()
                    body = response.content
                    return HttpFetchResult(
                        url=final_url,
                        original_url=url,
                        status_code=response.status_code,
                        content=body,
                        sha256=compute_sha256(body),
                        etag=response.headers.get("ETag", ""),
                        last_modified=response.headers.get("Last-Modified", ""),
                        content_type=response.headers.get("Content-Type", ""),
                        not_modified=False,
                        attempts=attempts,
                        size_bytes=len(body),
                    )
                except httpx.TimeoutException as exc:
                    self._last_request_at[domain] = self._now()
                    last_exc = exc
                    if attempts <= self.max_retries:
                        backoff = self.base_backoff_seconds * (2 ** (attempts - 1))
                        jitter = self._jitter(0.0, backoff * 0.5)
                        self._sleep(backoff + jitter)
                        continue
                    raise

            assert last_exc is not None
            raise last_exc

    def download_to_file(
        self,
        url: str,
        destination_path: Path,
        *,
        etag: str = "",
        last_modified: str = "",
        chunk_size: int = 65536,
    ) -> HttpFetchResult:
        """Descarga un recurso en streaming a disco con SHA-256 incremental y control de truncamiento."""
        domain = self._validate_target_url(url)
        lock = self._get_domain_lock(domain)

        headers: dict[str, str] = {"User-Agent": self.user_agent}
        if etag:
            headers["If-None-Match"] = etag
        if last_modified:
            headers["If-Modified-Since"] = last_modified

        destination_path.parent.mkdir(parents=True, exist_ok=True)
        temp_path = destination_path.with_suffix(destination_path.suffix + ".part")

        with lock:
            min_delay = self._check_robots(url, domain)
            attempts = 0
            last_exc: Exception | None = None

            while attempts <= self.max_retries:
                attempts += 1
                self._enforce_rate_limit(domain, min_delay)
                try:
                    with self._client.stream("GET", url, headers=headers) as response:
                        self._last_request_at[domain] = self._now()
                        final_url = str(response.url)
                        self._validate_target_url(final_url)

                        if response.status_code == 304:
                            return HttpFetchResult(
                                url=final_url,
                                original_url=url,
                                status_code=304,
                                content=b"",
                                sha256="",
                                etag=response.headers.get("ETag", etag),
                                last_modified=response.headers.get("Last-Modified", last_modified),
                                content_type=response.headers.get("Content-Type", ""),
                                not_modified=True,
                                attempts=attempts,
                                size_bytes=0,
                            )

                        if response.status_code in RETRYABLE_STATUS_CODES:
                            if attempts <= self.max_retries:
                                backoff = self.base_backoff_seconds * (2 ** (attempts - 1))
                                jitter = self._jitter(0.0, backoff * 0.5)
                                self._sleep(backoff + jitter)
                                continue
                            response.raise_for_status()

                        response.raise_for_status()

                        expected_length_raw = response.headers.get("Content-Length", "").strip()
                        expected_length = (
                            int(expected_length_raw) if expected_length_raw.isdigit() else None
                        )
                        hasher = hashlib.sha256()
                        total_bytes = 0

                        try:
                            with temp_path.open("wb") as handle:
                                for chunk in response.iter_bytes(chunk_size=chunk_size):
                                    if not chunk:
                                        continue
                                    handle.write(chunk)
                                    hasher.update(chunk)
                                    total_bytes += len(chunk)
                        except Exception:
                            temp_path.unlink(missing_ok=True)
                            raise

                        if expected_length is not None and total_bytes != expected_length:
                            temp_path.unlink(missing_ok=True)
                            raise IncompleteDownloadError(
                                f"Descarga incompleta para {final_url}: recibidos {total_bytes} bytes "
                                f"de {expected_length} declarados en Content-Length."
                            )

                        temp_path.replace(destination_path)
                        return HttpFetchResult(
                            url=final_url,
                            original_url=url,
                            status_code=response.status_code,
                            content=b"",
                            sha256=hasher.hexdigest(),
                            etag=response.headers.get("ETag", ""),
                            last_modified=response.headers.get("Last-Modified", ""),
                            content_type=response.headers.get("Content-Type", ""),
                            not_modified=False,
                            attempts=attempts,
                            size_bytes=total_bytes,
                        )
                except (httpx.TimeoutException, httpx.StreamError, IncompleteDownloadError) as exc:
                    temp_path.unlink(missing_ok=True)
                    self._last_request_at[domain] = self._now()
                    last_exc = exc
                    if attempts <= self.max_retries:
                        backoff = self.base_backoff_seconds * (2 ** (attempts - 1))
                        jitter = self._jitter(0.0, backoff * 0.5)
                        self._sleep(backoff + jitter)
                        continue
                    raise

            assert last_exc is not None
            raise last_exc
