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

import random
import threading
import time
from dataclasses import dataclass
from typing import Callable
from urllib.parse import urlparse
from urllib.robotparser import RobotFileParser

import httpx

from .base import compute_sha256

DEFAULT_USER_AGENT = "SANVIA-Bot/0.1 (+https://github.com/Blueisazul/salud-publica-platform)"
GOB_PE_MIN_DELAY_SECONDS = 5.0
RETRYABLE_STATUS_CODES = {429, 500, 502, 503, 504}


class RobotsDisallowedError(PermissionError):
    """Lanzado cuando robots.txt prohibe consultar la URL solicitada."""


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
        self._sleep = sleep_fn
        self._now = time_fn
        self._jitter = jitter_fn

        self._client = httpx.Client(
            timeout=httpx.Timeout(timeout_seconds),
            headers={"User-Agent": user_agent},
            follow_redirects=True,
            transport=transport,
        )
        self._domain_locks: dict[str, threading.Lock] = {}
        self._locks_guard = threading.Lock()
        self._last_request_at: dict[str, float] = {}
        self._robots_cache: dict[str, tuple[RobotFileParser, float | None]] = {}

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
            try:
                resp = self._client.get(robots_url)
                if resp.status_code == 200:
                    parser.parse(resp.text.splitlines())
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
            self._robots_cache[domain] = (parser, crawl_delay)

        parser, crawl_delay = self._robots_cache[domain]
        if not parser.can_fetch(self.user_agent, url):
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
        domain = self._normalize_domain(url)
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

                    if response.status_code == 304:
                        return HttpFetchResult(
                            url=str(response.url),
                            status_code=304,
                            content=b"",
                            sha256="",
                            etag=response.headers.get("ETag", etag),
                            last_modified=response.headers.get("Last-Modified", last_modified),
                            content_type=response.headers.get("Content-Type", ""),
                            not_modified=True,
                            attempts=attempts,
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
                        url=str(response.url),
                        status_code=response.status_code,
                        content=body,
                        sha256=compute_sha256(body),
                        etag=response.headers.get("ETag", ""),
                        last_modified=response.headers.get("Last-Modified", ""),
                        content_type=response.headers.get("Content-Type", ""),
                        not_modified=False,
                        attempts=attempts,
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
