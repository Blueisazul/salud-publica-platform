"""Pruebas de conectores con HTTP simulado (httpx.MockTransport, sin red real)."""

from __future__ import annotations

from pathlib import Path

import httpx
import pytest

from apps.ingestion.connectors import (
    PoliteHttpClient,
    RobotsDisallowedError,
    SyntheticFixtureConnector,
)

FIXTURES_DIR = Path(__file__).resolve().parents[1] / "fixtures"


@pytest.mark.connectors
def test_http_client_sends_user_agent_etag_and_handles_304():
    seen_headers: list[dict[str, str]] = []

    def handler(request: httpx.Request) -> httpx.Response:
        if request.url.path == "/robots.txt":
            return httpx.Response(200, text="User-agent: *\nAllow: /\n")
        seen_headers.append(dict(request.headers))
        if request.headers.get("if-none-match") == '"v1-etag"':
            return httpx.Response(304, headers={"ETag": '"v1-etag"'})
        return httpx.Response(
            200,
            content=b"payload-v1",
            headers={"ETag": '"v1-etag"', "Last-Modified": "Mon, 01 Dec 2026 00:00:00 GMT"},
        )

    transport = httpx.MockTransport(handler)
    sleeps: list[float] = []
    with PoliteHttpClient(transport=transport, sleep_fn=sleeps.append, default_min_delay_seconds=0.0) as client:
        first = client.get("https://example.invalid/data.csv")
        assert first.status_code == 200
        assert first.not_modified is False
        assert first.etag == '"v1-etag"'
        assert len(first.sha256) == 64
        assert "SANVIA-Bot" in seen_headers[0]["user-agent"]

        second = client.get(
            "https://example.invalid/data.csv",
            etag=first.etag,
            last_modified=first.last_modified,
        )
        assert second.status_code == 304
        assert second.not_modified is True
        assert seen_headers[1]["if-none-match"] == '"v1-etag"'


@pytest.mark.connectors
def test_http_client_retries_429_5xx_timeout_max_3_and_does_not_retry_404():
    attempts = {"count": 0}

    def handler(request: httpx.Request) -> httpx.Response:
        if request.url.path == "/robots.txt":
            return httpx.Response(200, text="User-agent: *\nAllow: /\n")
        attempts["count"] += 1
        if request.url.path == "/flaky":
            if attempts["count"] == 1:
                return httpx.Response(429)
            if attempts["count"] == 2:
                raise httpx.ReadTimeout("simulated timeout")
            if attempts["count"] == 3:
                return httpx.Response(503)
            return httpx.Response(200, content=b"ok-on-4th-attempt")
        return httpx.Response(404)

    sleeps: list[float] = []
    transport = httpx.MockTransport(handler)
    with PoliteHttpClient(
        transport=transport,
        max_retries=3,
        base_backoff_seconds=0.1,
        default_min_delay_seconds=0.0,
        sleep_fn=sleeps.append,
        jitter_fn=lambda a, b: 0.05,
    ) as client:
        res = client.get("https://example.invalid/flaky")
        assert res.status_code == 200
        assert res.attempts == 4  # 1 intento inicial + 3 reintentos
        assert len(sleeps) == 3

        attempts["count"] = 0
        with pytest.raises(httpx.HTTPStatusError):
            client.get("https://example.invalid/missing")
        assert attempts["count"] == 1  # No reintenta 404


@pytest.mark.connectors
def test_http_client_respects_robots_disallow_and_gob_pe_5s_min_delay():
    def handler(request: httpx.Request) -> httpx.Response:
        if request.url.host == "www.gob.pe" and request.url.path == "/robots.txt":
            return httpx.Response(
                200,
                text="User-agent: *\nCrawl-delay: 2\nDisallow: /privado/\n",
            )
        return httpx.Response(200, content=b"<html>ok</html>")

    sleeps: list[float] = []
    clock = {"t": 100.0}

    def fake_now() -> float:
        return clock["t"]

    def fake_sleep(seconds: float) -> None:
        sleeps.append(seconds)
        clock["t"] += seconds

    transport = httpx.MockTransport(handler)
    with PoliteHttpClient(
        transport=transport,
        sleep_fn=fake_sleep,
        time_fn=fake_now,
        default_min_delay_seconds=1.0,
    ) as client:
        with pytest.raises(RobotsDisallowedError):
            client.get("https://www.gob.pe/privado/recurso")

        r1 = client.get("https://www.gob.pe/institucion/minsa/normas-legales")
        r2 = client.get("https://www.gob.pe/institucion/minsa/normas-legales?page=2")
        assert r1.status_code == 200 and r2.status_code == 200
        # Aunque robots.txt pidio 2s, ADR-09 impone minimo >= 5.0 s para gob.pe
        assert any(s >= 5.0 for s in sleeps)


@pytest.mark.connectors
def test_http_client_validates_bounds():
    with pytest.raises(ValueError):
        PoliteHttpClient(timeout_seconds=60.0)
    with pytest.raises(ValueError):
        PoliteHttpClient(max_retries=5)


@pytest.mark.connectors
def test_http_client_enforces_max_one_concurrent_request_per_domain():
    import threading
    import time

    active = {"now": 0, "max_seen": 0}
    guard = threading.Lock()

    def handler(request: httpx.Request) -> httpx.Response:
        if request.url.path == "/robots.txt":
            return httpx.Response(200, text="User-agent: *\nAllow: /\n")
        with guard:
            active["now"] += 1
            active["max_seen"] = max(active["max_seen"], active["now"])
        time.sleep(0.05)
        with guard:
            active["now"] -= 1
        return httpx.Response(200, content=b"ok")

    transport = httpx.MockTransport(handler)
    with PoliteHttpClient(
        transport=transport,
        default_min_delay_seconds=0.0,
        sleep_fn=lambda _: None,
    ) as client:
        threads = [
            threading.Thread(target=client.get, args=(f"https://example.invalid/item/{i}",))
            for i in range(3)
        ]
        for t in threads:
            t.start()
        for t in threads:
            t.join()

    assert active["max_seen"] == 1


@pytest.mark.connectors
def test_synthetic_html_connector_parses_with_beautifulsoup():
    connector = SyntheticFixtureConnector(
        source_code="SYN-SRC-04",
        resource_identifier="norms-html",
        canonical_url="https://example.invalid/normas",
        fixture_format="HTML",
        entity_kind="Document",
        fixture_path=FIXTURES_DIR / "documents_synthetic.html",
    )
    meta = connector.fetch_metadata()
    artifact = connector.download_or_collect(meta)
    rows, issues, fatal = connector.parse_to_staging(artifact)
    validation = connector.validate(artifact, rows, issues, fatal)
    report = connector.emit_run_report(artifact, validation)

    assert fatal is None
    assert len(validation.valid_records) == 2
    assert report.approval_status == "PENDING"
    assert report.validation_status == "PASSED"
