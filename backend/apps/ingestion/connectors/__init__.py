"""Conectores independientes de adquisicion (desacoplados del ORM Django — ADR-09)."""

from .base import (
    CollectedArtifact,
    ConnectorIssue,
    ResourceMetadata,
    RunReport,
    SourceConnector,
    StagingRecord,
    ValidationResult,
    compute_sha256,
)
from .gob_pe_minsa import (
    GobPeMinsaConnector,
    assert_url_respects_gobpe_robots_rules,
    build_gobpe_minsa_normas_url,
)
from .http_client import (
    DisallowedDomainError,
    HttpFetchResult,
    IncompleteDownloadError,
    PoliteHttpClient,
    RobotsDisallowedError,
)
from .renipress import (
    LicenseVerificationError,
    MetadataVerificationError,
    RenipressPndaConnector,
    parse_renipress_dcat_xml,
    verify_pnda_odc_by_license_html,
)
from .synthetic import SyntheticFixtureConnector

__all__ = [
    "CollectedArtifact",
    "ConnectorIssue",
    "DisallowedDomainError",
    "GobPeMinsaConnector",
    "HttpFetchResult",
    "IncompleteDownloadError",
    "LicenseVerificationError",
    "MetadataVerificationError",
    "PoliteHttpClient",
    "RenipressPndaConnector",
    "ResourceMetadata",
    "RobotsDisallowedError",
    "RunReport",
    "SourceConnector",
    "StagingRecord",
    "SyntheticFixtureConnector",
    "ValidationResult",
    "assert_url_respects_gobpe_robots_rules",
    "build_gobpe_minsa_normas_url",
    "compute_sha256",
    "parse_renipress_dcat_xml",
    "verify_pnda_odc_by_license_html",
]
