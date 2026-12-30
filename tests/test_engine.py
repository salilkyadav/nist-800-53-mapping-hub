"""Unit tests for MappingHub bidirectional lookup, transitive mapping, coverage, diff, and reuse."""

from __future__ import annotations

import pytest

from nist_mapping_hub.engine import MappingHub
from nist_mapping_hub.loader import format_display_sp800_53_id, normalize_sp800_53_id


@pytest.fixture(scope="module")
def hub() -> MappingHub:
    return MappingHub()


def test_id_normalization_and_formatting() -> None:
    assert normalize_sp800_53_id("AC-01") == "ac-1"
    assert normalize_sp800_53_id("AC-02(03)") == "ac-2.3"
    assert normalize_sp800_53_id("ac-2(1)") == "ac-2.1"
    assert normalize_sp800_53_id("IA") == "ia"
    assert format_display_sp800_53_id("ac-2.3") == "AC-2(3)"
    assert format_display_sp800_53_id("ac-1") == "AC-1"
    assert format_display_sp800_53_id("ia") == "IA"


def test_bidirectional_lookup(hub: MappingHub) -> None:
    # Forward: SP 800-53 -> external frameworks
    ac2_all = hub.lookup_by_sp800_53("AC-2")
    assert len(ac2_all) > 0
    fws = {r.framework_id for r in ac2_all}
    assert "iso27001-2022" in fws
    assert "sp800-171r3" in fws

    # Official-only filter excludes curated
    ac2_official = hub.lookup_by_sp800_53("AC-2", include_curated=False)
    assert all(r.provenance_class == "official" for r in ac2_official)

    # Reverse: external framework -> SP 800-53
    iso_res = hub.lookup_by_framework("iso27001-2022", "A.5.18")
    assert any(r.target_sp800_53_id == "ac-2" for r in iso_res)

    # Prefix reverse lookup
    csf_prefix = hub.lookup_by_framework("csf-2.0", "GV.OC*")
    assert len(csf_prefix) > 0


def test_transitive_mapping_flags_derived_and_lower_confidence(hub: MappingHub) -> None:
    derived = hub.transitive_map("csf-1.1", "iso27001-2022")
    assert len(derived) > 50
    for tm in derived:
        assert tm.provenance_class == "derived"
        assert tm.confidence in {"low", "medium"}
        assert "SME validation" in tm.warning

    # Official-to-official transitive mapping caps at medium confidence
    off_derived = hub.transitive_map("csf-1.1", "sp800-171r3", include_curated=False)
    assert len(off_derived) > 10
    assert all(tm.confidence == "medium" for tm in off_derived)

    # Same framework returns empty
    assert hub.transitive_map("csf-1.1", "csf-1.1") == []


def test_baseline_coverage_and_gaps(hub: MappingHub) -> None:
    rep = hub.baseline_coverage("sp800-53b-low", "iso27001-2022")
    assert rep.total_baseline_controls == 149
    assert len(rep.directly_mapped_controls) > 50
    assert (
        len(rep.directly_mapped_controls)
        + len(rep.family_only_mapped_controls)
        + len(rep.unmapped_controls)
        == rep.total_baseline_controls
    )
    assert 0.0 < rep.direct_coverage_pct <= 100.0

    # Family-level CSF 2.0 coverage shows family_only matches
    csf2_rep = hub.baseline_coverage("fedramp-rev5-moderate", "csf-2.0")
    assert csf2_rep.total_baseline_controls == 323
    assert len(csf2_rep.family_only_mapped_controls) > 0

    with pytest.raises(ValueError):
        hub.baseline_coverage("nonexistent-baseline", "iso27001-2022")


def test_version_diff_r4_to_r5(hub: MappingHub) -> None:
    all_diffs = hub.version_diff()
    assert len(all_diffs) > 1000
    new_sr = hub.version_diff(change_type="new", family="sr")
    assert len(new_sr) > 0
    ac1 = hub.version_diff(control_id="AC-1")
    assert len(ac1) == 1
    assert ac1[0].substantive_change is True


def test_evidence_reuse_matrix(hub: MappingHub) -> None:
    rows = hub.evidence_reuse_matrix(baseline_name="sp800-53b-moderate", min_frameworks=3)
    assert len(rows) > 10
    assert rows[0].framework_count >= rows[-1].framework_count
    assert all(r.framework_count >= 3 for r in rows)
