"""OSCAL v1.2.3 mapping-collection generator and official JSON Schema validator."""

from __future__ import annotations

import json
import uuid
from pathlib import Path
from typing import Any

import regex
from jsonschema import Draft7Validator, FormatChecker, ValidationError, validators

from .models import MappingRecord, Provenance

OSCAL_VERSION = "1.2.3"
SP800_53_CATALOG_HREF = (
    "https://raw.githubusercontent.com/usnistgov/oscal-content/main/"
    "nist.gov/SP800-53/rev5/json/NIST_SP-800-53_rev5_catalog.json"
)
NAMESPACE_UUID = uuid.UUID("7f3b9c10-8005-4352-a001-000000000001")


def _unicode_pattern_validator(validator: Any, patrn: str, instance: Any, schema: Any) -> Any:
    r"""Support ECMA-262 Unicode property escapes (p{L}, p{N}) used in NIST OSCAL schemas."""
    if validator.is_type(instance, "string") and not regex.search(patrn, instance):
        yield ValidationError(f"{instance!r} does not match {patrn!r}")


OscalDraft7Validator = validators.extend(
    Draft7Validator,
    validators={"pattern": _unicode_pattern_validator},
)


def deterministic_uuid(key: str) -> str:
    """Generate a deterministic RFC 4122 UUIDv5 for reproducible OSCAL exports."""
    return str(uuid.uuid5(NAMESPACE_UUID, key))


def build_oscal_mapping_collection(
    framework_meta: dict[str, Any],
    provenance: Provenance,
    records: list[MappingRecord],
    last_modified: str = "2026-12-30T12:00:00Z",
) -> dict[str, Any]:
    """Build a schema-valid OSCAL v1.2.3 mapping-collection JSON document."""
    fw_id = framework_meta["id"]
    fw_name = framework_meta["name"]
    fw_ver = framework_meta["version"]
    source_href = framework_meta.get("catalog_href") or provenance.source_url

    author_party_uuid = deterministic_uuid(f"party:{provenance.authority}")
    maintainer_party_uuid = deterministic_uuid("party:salil-kumar-yadav")

    parties: list[dict[str, Any]] = [
        {
            "uuid": maintainer_party_uuid,
            "type": "person",
            "name": "Salil Kumar Yadav",
            "remarks": "Repository maintainer and GRC/cybersecurity practitioner.",
        }
    ]
    responsible_parties: list[dict[str, Any]] = [
        {"role-id": "maintainer", "party-uuids": [maintainer_party_uuid]}
    ]
    if provenance.provenance_class == "official":
        parties.append(
            {
                "uuid": author_party_uuid,
                "type": "organization",
                "name": provenance.authority,
                "remarks": f"Authoritative publisher of {provenance.source_document}.",
            }
        )
        responsible_parties.append(
            {"role-id": "author", "party-uuids": [author_party_uuid]}
        )
    else:
        responsible_parties.append(
            {"role-id": "author", "party-uuids": [maintainer_party_uuid]}
        )

    maps: list[dict[str, Any]] = []
    for rec in records:
        target_props = [
            {"name": "target-granularity", "value": rec.target_granularity}
        ]
        map_props = [
            {"name": "provenance-class", "value": rec.provenance_class},
            {"name": "confidence", "value": rec.confidence},
            {"name": "source-document", "value": rec.source_document},
            {"name": "source-version", "value": rec.source_version},
            {"name": "retrieved-date", "value": rec.retrieved_date},
        ]
        maps.append(
            {
                "uuid": deterministic_uuid(f"map:{fw_id}:{rec.mapping_id}"),
                "relationship": rec.relationship,
                "sources": [
                    {
                        "type": "control",
                        "id-ref": rec.source_control_id,
                        "remarks": rec.source_control_title,
                    }
                ],
                "targets": [
                    {
                        "type": "control",
                        "id-ref": rec.target_sp800_53_id,
                        "props": target_props,
                    }
                ],
                "props": map_props,
                "remarks": rec.rationale,
            }
        )

    doc: dict[str, Any] = {
        "mapping-collection": {
            "uuid": deterministic_uuid(f"collection:{fw_id}:{fw_ver}"),
            "metadata": {
                "title": f"{fw_name} ({fw_ver}) to NIST SP 800-53 Rev 5.2.0 Control Mapping",
                "last-modified": last_modified,
                "version": "1.0.0",
                "oscal-version": OSCAL_VERSION,
                "roles": [
                    {"id": "author", "title": "Mapping Author / Source Authority"},
                    {"id": "maintainer", "title": "OSCAL Packaging Maintainer"},
                ],
                "parties": parties,
                "responsible-parties": responsible_parties,
                "props": [
                    {"name": "provenance-class", "value": provenance.provenance_class},
                    {"name": "source-document", "value": provenance.source_document},
                    {"name": "source-version", "value": provenance.source_version},
                    {"name": "retrieved-date", "value": provenance.retrieved_date},
                    {"name": "data-license", "value": provenance.license},
                ],
                "links": [
                    {"href": provenance.source_url, "rel": "reference"}
                ],
                "remarks": (
                    f"Provenance class: {provenance.provenance_class}. "
                    f"Source: {provenance.source_document} ({provenance.source_version}), "
                    f"retrieved {provenance.retrieved_date}."
                ),
            },
            "provenance": {
                "method": provenance.method,
                "matching-rationale": provenance.matching_rationale,
                "status": "complete",
                "mapping-description": (
                    f"{provenance.provenance_class.capitalize()} mapping from {fw_name} {fw_ver} "
                    f"to NIST SP 800-53 Rev 5.2.0. Authority: {provenance.authority}."
                ),
            },
            "mappings": [
                {
                    "uuid": deterministic_uuid(f"mapping:{fw_id}:sp800-53r5"),
                    "source-resource": {
                        "type": "catalog",
                        "href": source_href,
                    },
                    "target-resource": {
                        "type": "catalog",
                        "href": SP800_53_CATALOG_HREF,
                    },
                    "maps": maps,
                }
            ],
        }
    }
    return doc


def validate_oscal_mapping_document(
    document: dict[str, Any],
    schema_path: Path,
) -> list[str]:
    """Validate an OSCAL v1.2.3 mapping-collection dict against the official NIST JSON Schema.

    Returns a list of error strings (empty list means valid).
    """
    with schema_path.open("r", encoding="utf-8") as f:
        schema = json.load(f)
    validator = OscalDraft7Validator(schema, format_checker=FormatChecker())
    errors: list[str] = []
    for err in sorted(validator.iter_errors(document), key=lambda e: list(e.path)):
        loc = ".".join(str(p) for p in err.path) or "<root>"
        errors.append(f"{loc}: {err.message}")
    return errors
