"""Data-integrity, provenance, and OSCAL v1.2.3 schema validation tests."""

from __future__ import annotations

import pytest

from nist_mapping_hub.engine import MappingHub
from nist_mapping_hub.integrity import run_integrity_checks


@pytest.fixture(scope="module")
def hub() -> MappingHub:
    return MappingHub()


def test_full_integrity_and_oscal_schema(hub: MappingHub) -> None:
    report = run_integrity_checks(hub, validate_oscal_exports=True)
    assert report.ok, f"Integrity errors: {report.errors[:10]}"
    assert report.checked_mappings >= 1900
    assert report.checked_baselines == 8
    assert report.checked_oscal_files == 7
    assert len(report.errors) == 0


def test_official_and_curated_separation(hub: MappingHub) -> None:
    official_hub = MappingHub(include_official=True, include_curated=False)
    curated_hub = MappingHub(include_official=False, include_curated=True)

    assert len(official_hub.records) > 1500
    assert all(r.provenance_class == "official" for r in official_hub.records)

    assert len(curated_hub.records) > 350
    assert all(r.provenance_class == "curated" for r in curated_hub.records)
    assert len(official_hub.records) + len(curated_hub.records) == len(hub.records)


def test_iso_full_annex_a_coverage(hub: MappingHub) -> None:
    iso27k_ids = {
        r.source_control_id for r in hub.records if r.framework_id == "iso27001-2022"
    }
    iso42k_ids = {
        r.source_control_id for r in hub.records if r.framework_id == "iso42001-2023"
    }
    airmf_ids = {
        r.source_control_id for r in hub.records if r.framework_id == "ai-rmf-1.0"
    }
    assert len(iso27k_ids) == 93
    assert len(iso42k_ids) == 38
    assert len(airmf_ids) == 72
