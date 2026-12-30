"""End-to-end CLI tests for the nist-map command."""

from __future__ import annotations

import json
from pathlib import Path

from click.testing import CliRunner

from nist_mapping_hub.cli import main


def test_cli_info_json() -> None:
    runner = CliRunner()
    res = runner.invoke(main, ["info", "--json"])
    assert res.exit_code == 0
    data = json.loads(res.output)
    assert data["catalog_version"] == "5.2.0"
    assert data["total_mappings"] >= 1900


def test_cli_lookup_forward_and_reverse() -> None:
    runner = CliRunner()
    fwd = runner.invoke(main, ["lookup", "AC-2", "--json"])
    assert fwd.exit_code == 0
    assert len(json.loads(fwd.output)) > 0

    rev = runner.invoke(main, ["lookup", "A.5.18", "--reverse", "-f", "iso27001-2022", "--json"])
    assert rev.exit_code == 0
    rev_data = json.loads(rev.output)
    assert any(r["target_sp800_53_id"] == "ac-2" for r in rev_data)


def test_cli_transitive_coverage_diff_reuse_validate(tmp_path: Path) -> None:
    runner = CliRunner()

    tr = runner.invoke(main, ["transitive", "--from", "csf-1.1", "--to", "iso27001-2022", "--json"])
    assert tr.exit_code == 0
    tr_data = json.loads(tr.output)
    assert len(tr_data) > 0
    assert tr_data[0]["provenance_class"] == "derived"

    cov = runner.invoke(main, ["coverage", "-b", "sp800-53b-low", "-f", "iso27001-2022", "--json"])
    assert cov.exit_code == 0
    assert json.loads(cov.output)["total_baseline_controls"] == 149

    df = runner.invoke(main, ["diff", "--family", "sr", "--change-type", "new", "--json"])
    assert df.exit_code == 0
    assert len(json.loads(df.output)) > 0

    er = runner.invoke(main, ["evidence-reuse", "-b", "sp800-53b-moderate", "--min-frameworks", "3", "--json"])
    assert er.exit_code == 0
    assert len(json.loads(er.output)) > 0

    val = runner.invoke(main, ["validate", "--strict"])
    assert val.exit_code == 0

    exp = runner.invoke(main, ["export", "--output-dir", str(tmp_path)])
    assert exp.exit_code == 0
    assert (tmp_path / "xlsx" / "nist-800-53-mapping-hub.xlsx").exists()


def test_cli_rich_table_modes() -> None:
    runner = CliRunner()
    for args in [
        ["info"],
        ["lookup", "AC-2", "--no-family"],
        ["lookup", "NONEXISTENT-999"],
        ["transitive", "--from", "csf-1.1", "--to", "iso27001-2022", "--limit", "5"],
        ["coverage", "-b", "sp800-53b-low", "-f", "iso27001-2022"],
        ["diff", "--control", "AC-1"],
        ["evidence-reuse", "-b", "sp800-53b-low", "--min-frameworks", "2", "--limit", "5"],
    ]:
        res = runner.invoke(main, args)
        assert res.exit_code == 0, f"Failed for {args}: {res.output}"
