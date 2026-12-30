"""Tests for the expanded council-review fixes."""

import hashlib
from pathlib import Path

from click.testing import CliRunner

from nist_mapping_hub.cli import main
from nist_mapping_hub.engine import MappingHub
from nist_mapping_hub.exporters import normalize_xlsx_archive

ROOT = Path(__file__).resolve().parents[1]


def test_lookup_no_match_exits_nonzero() -> None:
    res = CliRunner().invoke(main, ["lookup", "NONEXISTENT-999"])
    assert res.exit_code == 1
    res = CliRunner().invoke(main, ["lookup", "NONEXISTENT-999", "--json"])
    assert res.exit_code == 1
    assert res.output.strip() == "[]"


def test_reverse_prefix_requires_star() -> None:
    hub = MappingHub(ROOT)
    assert hub.lookup_by_framework("iso27001-2022", "A.5") == []
    assert len(hub.lookup_by_framework("iso27001-2022", "A.5.*")) > 1


def test_curated_equivalences_are_one_to_one() -> None:
    hub = MappingHub(ROOT)
    by_source: dict[tuple[str, str], set[str]] = {}
    for rec in hub.records:
        if rec.provenance_class == "curated" and rec.relationship == "equivalent-to":
            by_source.setdefault((rec.framework_id, rec.source_control_id), set()).add(rec.target_sp800_53_id)
    assert all(len(v) == 1 for v in by_source.values())


def test_ai_rmf_subcategory_overrides() -> None:
    hub = MappingHub(ROOT)
    targets = {r.target_sp800_53_id for r in hub.lookup_by_framework("ai-rmf-1.0", "GOVERN_1.6")}
    assert targets == {"cm-8", "pm-5"}


def test_xlsx_export_is_deterministic(tmp_path: Path) -> None:
    runner = CliRunner()
    hashes = []
    for name in ("a", "b"):
        out = tmp_path / name
        res = runner.invoke(main, ["export", "--output-dir", str(out)])
        assert res.exit_code == 0, res.output
        data = (out / "xlsx" / "nist-800-53-mapping-hub.xlsx").read_bytes()
        hashes.append(hashlib.sha256(data).hexdigest())
    assert hashes[0] == hashes[1]
    assert callable(normalize_xlsx_archive)


def test_source_checksum_manifest_lists_sources() -> None:
    text = (ROOT / "docs" / "source-checksums.sha256").read_text()
    assert ".sources/oscal_sp800-53_rev5_catalog.json" in text
    assert "schemas/v1.2.3/oscal_mapping_schema.json" in text
