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
from .http_client import HttpFetchResult, PoliteHttpClient, RobotsDisallowedError
from .synthetic import SyntheticFixtureConnector

__all__ = [
    "CollectedArtifact",
    "ConnectorIssue",
    "HttpFetchResult",
    "PoliteHttpClient",
    "ResourceMetadata",
    "RobotsDisallowedError",
    "RunReport",
    "SourceConnector",
    "StagingRecord",
    "SyntheticFixtureConnector",
    "ValidationResult",
    "compute_sha256",
]
