"""Pure first-IIT-source manifest; no storage, service, network or credentials."""

from __future__ import annotations

import json
from typing import Any

AIFORDABLE_REPOSITORY = "Blacksp1d3r/AIfordable"
_MANAGED_SCHEMA = "runner.fabric/managed-repositories/v1"


def first_iit_source_manifest() -> dict[str, Any]:
    """Build the existing Fabric managed-set schema for exactly one source."""
    return {
        "schemaVersion": _MANAGED_SCHEMA,
        "repositories": [{
            "provider": "github",
            "repository": AIFORDABLE_REPOSITORY,
            "defaultBranch": "main",
            "backupPolicy": "source.standard",
            "restorePolicy": "source.standard",
        }],
    }


def first_iit_source_manifest_json() -> str:
    """Return canonical portable candidate bytes, without writing any files."""
    return json.dumps(
        first_iit_source_manifest(),
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=True,
    ) + "\n"
