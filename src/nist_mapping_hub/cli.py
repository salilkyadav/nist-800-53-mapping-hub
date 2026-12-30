"""Command-line interface (nist-map) for the NIST SP 800-53 Mapping Hub."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import click
from rich.console import Console
from rich.table import Table

from .engine import MappingHub
from .exporters import export_csv, export_markdown, export_oscal, export_xlsx
from .integrity import run_integrity_checks
from .loader import DataNotFoundError, format_display_sp800_53_id

console = Console()


@click.group()
@click.option(
    "--repo-root",
    type=click.Path(exists=True, file_okay=False, path_type=Path),
    default=None,
    help="Path to the nist-800-53-mapping-hub repository root.",
)
@click.pass_context
def main(ctx: click.Context, repo_root: Path | None) -> None:
    """Institution-grade NIST SP 800-53 Rev 5 control mapping CLI."""
    ctx.ensure_object(dict)
    try:
        ctx.obj["hub"] = MappingHub(repo_root=repo_root)
    except (DataNotFoundError, FileNotFoundError) as exc:
        raise click.ClickException(str(exc)) from exc


@main.command()
@click.option("--json", "as_json", is_flag=True, help="Output machine-readable JSON.")
@click.pass_context
def info(ctx: click.Context, as_json: bool) -> None:
    """Show catalog, baseline, and framework mapping summary."""
    hub: MappingHub = ctx.obj["hub"]
    summary = hub.summary()
    if as_json:
        click.echo(json.dumps(summary, indent=2))
        return

    console.print(
        f"[bold]NIST SP 800-53 Rev {summary['catalog_version']}[/bold] — "
        f"{summary['families']} families, {summary['controls_total']} controls "
        f"({summary['controls_active']} active, {summary['controls_withdrawn']} withdrawn)"
    )
    console.print(
        f"Total mappings: [bold]{summary['total_mappings']}[/bold] "
        f"(official: {summary['official_mappings']}, curated: {summary['curated_mappings']})"
    )

    t = Table(title="Supported Frameworks")
    t.add_column("ID", style="cyan")
    t.add_column("Name")
    t.add_column("Version")
    t.add_column("Provenance")
    t.add_column("Mappings", justify="right")
    for fw_id, meta in summary["frameworks"].items():
        t.add_row(
            fw_id,
            meta["name"],
            meta["version"],
            meta["provenance_class"],
            str(meta["mappings"]),
        )
    console.print(t)


@main.command()
@click.argument("control_id")
@click.option("--framework", "-f", default=None, help="Filter by external framework ID (or source framework when --reverse is set).")
@click.option("--reverse", "-r", is_flag=True, help="Look up from external framework control -> SP 800-53 Rev 5.")
@click.option("--official-only", is_flag=True, help="Exclude author/community-curated mappings.")
@click.option("--no-family", is_flag=True, help="Exclude family-level mappings when looking up an SP 800-53 control.")
@click.option("--json", "as_json", is_flag=True, help="Output machine-readable JSON.")
@click.pass_context
def lookup(
    ctx: click.Context,
    control_id: str,
    framework: str | None,
    reverse: bool,
    official_only: bool,
    no_family: bool,
    as_json: bool,
) -> None:
    """Bidirectional control lookup (SP 800-53 <-> external framework)."""
    hub: MappingHub = ctx.obj["hub"]
    if reverse:
        if not framework:
            raise click.UsageError("--framework is required when using --reverse.")
        results = hub.lookup_by_framework(
            framework_id=framework,
            control_id=control_id,
            include_curated=not official_only,
        )
    else:
        results = hub.lookup_by_sp800_53(
            control_id=control_id,
            framework_id=framework,
            include_curated=not official_only,
            include_family_matches=not no_family,
        )

    if not results:
        if as_json:
            click.echo("[]")
        else:
            console.print(f"[yellow]No mappings found for '{control_id}'.[/yellow]")
        ctx.exit(1)

    if as_json:
        click.echo(json.dumps([r.to_dict() for r in results], indent=2))
        return

    t = Table(title=f"Mappings for {control_id} ({len(results)} found)")
    t.add_column("Framework", style="cyan")
    t.add_column("Source ID")
    t.add_column("SP 800-53")
    t.add_column("Relationship")
    t.add_column("Provenance")
    t.add_column("Confidence")
    for r in results:
        t.add_row(
            r.framework_id,
            r.source_control_id,
            format_display_sp800_53_id(r.target_sp800_53_id),
            r.relationship,
            r.provenance_class,
            r.confidence,
        )
    console.print(t)


@main.command()
@click.option("--from", "source_fw", required=True, help="Source framework ID (e.g., csf-1.1, sp800-171r3).")
@click.option("--to", "target_fw", required=True, help="Target framework ID (e.g., iso27001-2022, privacy-1.0).")
@click.option("--control", default=None, help="Optional source control ID filter.")
@click.option("--official-only", is_flag=True, help="Only traverse official hops.")
@click.option("--limit", default=25, show_default=True, help="Max rows to display in table mode.")
@click.option("--json", "as_json", is_flag=True, help="Output machine-readable JSON.")
@click.pass_context
def transitive(
    ctx: click.Context,
    source_fw: str,
    target_fw: str,
    control: str | None,
    official_only: bool,
    limit: int,
    as_json: bool,
) -> None:
    """Derive two-hop transitive mappings via SP 800-53 Rev 5 (flagged derived & lower confidence)."""
    hub: MappingHub = ctx.obj["hub"]
    known = {k.lower() for k in hub.frameworks}
    for fw in (source_fw, target_fw):
        if fw.strip().lower() not in known:
            raise click.UsageError(
                f"Unknown framework '{fw}'. Available: {', '.join(sorted(hub.frameworks))}"
            )
    results = hub.transitive_map(
        source_framework=source_fw,
        target_framework=target_fw,
        source_control_id=control,
        include_curated=not official_only,
    )
    if as_json:
        click.echo(json.dumps([r.to_dict() for r in results], indent=2))
        return

    if not results:
        console.print("[yellow]No transitive mappings found.[/yellow]")
        return

    console.print(
        "[yellow]Note:[/yellow] All transitive mappings are [bold]derived[/bold] via SP 800-53 Rev 5 "
        "with reduced confidence and require SME review before audit reliance."
    )
    t = Table(title=f"Transitive: {source_fw} -> SP 800-53 -> {target_fw} ({len(results)} total)")
    t.add_column(source_fw, style="cyan")
    t.add_column("Via 800-53")
    t.add_column(target_fw, style="green")
    t.add_column("Derived Rel")
    t.add_column("Confidence")
    for r in results[:limit]:
        t.add_row(
            r.source_control_id,
            format_display_sp800_53_id(r.via_sp800_53_id),
            r.target_control_id,
            r.derived_relationship,
            f"{r.confidence} (derived)",
        )
    console.print(t)


@main.command()
@click.option("--baseline", "-b", required=True, help="Baseline key (e.g., sp800-53b-moderate, fedramp-rev5-high).")
@click.option("--framework", "-f", required=True, help="Framework ID to evaluate against the baseline.")
@click.option("--official-only", is_flag=True, help="Only count official mappings.")
@click.option("--json", "as_json", is_flag=True, help="Output machine-readable JSON.")
@click.pass_context
def coverage(
    ctx: click.Context,
    baseline: str,
    framework: str,
    official_only: bool,
    as_json: bool,
) -> None:
    """Compute baseline coverage and gap analysis for a framework."""
    hub: MappingHub = ctx.obj["hub"]
    try:
        report = hub.baseline_coverage(
            baseline_name=baseline,
            framework_id=framework,
            include_curated=not official_only,
        )
    except ValueError as exc:
        raise click.UsageError(str(exc)) from exc
    if as_json:
        click.echo(json.dumps(report.to_dict(), indent=2))
        return

    console.print(
        f"[bold]{report.framework_id}[/bold] vs [bold]{report.baseline_name}[/bold]: "
        f"Direct {len(report.directly_mapped_controls)}/{report.total_baseline_controls} "
        f"({report.direct_coverage_pct}%), "
        f"Family-only {len(report.family_only_mapped_controls)}, "
        f"Unmapped {len(report.unmapped_controls)}"
    )
    t = Table(title="Coverage by SP 800-53 Family")
    t.add_column("Family", style="cyan")
    t.add_column("Total", justify="right")
    t.add_column("Direct", justify="right")
    t.add_column("Family-Only", justify="right")
    t.add_column("Unmapped", justify="right")
    for fam, stats in report.by_family.items():
        t.add_row(
            fam.upper(),
            str(stats["total"]),
            str(stats["direct"]),
            str(stats["family_only"]),
            str(stats["unmapped"]),
        )
    console.print(t)


@main.command()
@click.option("--change-type", default=None, help="Filter: new, modified, withdrawn, editorial, unchanged.")
@click.option("--substantive-only", is_flag=True, help="Show only substantive (non-editorial) changes.")
@click.option("--family", default=None, help="Filter by SP 800-53 family (e.g., ac, sr, pt).")
@click.option("--control", default=None, help="Filter by specific control ID (e.g., AC-2).")
@click.option("--limit", default=25, show_default=True)
@click.option("--json", "as_json", is_flag=True, help="Output machine-readable JSON.")
@click.pass_context
def diff(
    ctx: click.Context,
    change_type: str | None,
    substantive_only: bool,
    family: str | None,
    control: str | None,
    limit: int,
    as_json: bool,
) -> None:
    """Inspect official NIST SP 800-53 Rev 4 -> Rev 5 control changes."""
    hub: MappingHub = ctx.obj["hub"]
    entries = hub.version_diff(
        change_type=change_type,
        substantive_only=substantive_only,
        family=family,
        control_id=control,
    )
    if as_json:
        click.echo(json.dumps([e.to_dict() for e in entries], indent=2))
        return

    t = Table(title=f"SP 800-53 Rev 4 -> Rev 5 Diff ({len(entries)} matches)")
    t.add_column("Control", style="cyan")
    t.add_column("Change Type")
    t.add_column("Substantive")
    t.add_column("Title")
    for e in entries[:limit]:
        t.add_row(e.control_id, e.change_type, "Yes" if e.substantive_change else "No", e.title[:60])
    console.print(t)


@main.command("evidence-reuse")
@click.option("--baseline", "-b", default=None, help="Optional baseline filter.")
@click.option("--min-frameworks", default=2, show_default=True, help="Minimum number of mapped frameworks.")
@click.option("--official-only", is_flag=True, help="Only count official mappings.")
@click.option("--limit", default=25, show_default=True)
@click.option("--json", "as_json", is_flag=True, help="Output machine-readable JSON.")
@click.pass_context
def evidence_reuse(
    ctx: click.Context,
    baseline: str | None,
    min_frameworks: int,
    official_only: bool,
    limit: int,
    as_json: bool,
) -> None:
    """Generate an evidence-reuse matrix across frameworks."""
    hub: MappingHub = ctx.obj["hub"]
    try:
        rows = hub.evidence_reuse_matrix(
            baseline_name=baseline,
            min_frameworks=min_frameworks,
            include_curated=not official_only,
        )
    except ValueError as exc:
        raise click.UsageError(str(exc)) from exc
    if as_json:
        click.echo(json.dumps([r.to_dict() for r in rows], indent=2))
        return

    t = Table(title=f"Evidence-Reuse Matrix ({len(rows)} SP 800-53 controls >= {min_frameworks} frameworks)")
    t.add_column("SP 800-53", style="cyan")
    t.add_column("Title")
    t.add_column("Frameworks", justify="right")
    t.add_column("Mapped Controls")
    for r in rows[:limit]:
        mapped_str = "; ".join(f"{fw}: {','.join(cids[:3])}" for fw, cids in r.framework_mappings.items())
        t.add_row(
            format_display_sp800_53_id(r.sp800_53_id),
            r.sp800_53_title[:38],
            str(r.framework_count),
            mapped_str[:75],
        )
    console.print(t)


@main.command()
@click.option("--strict", is_flag=True, help="Exit non-zero on any error.")
@click.option("--skip-oscal", is_flag=True, help="Skip OSCAL JSON Schema validation.")
@click.pass_context
def validate(ctx: click.Context, strict: bool, skip_oscal: bool) -> None:
    """Run data-integrity checks (dangling IDs, duplicates, provenance, OSCAL v1.2.3 schema)."""
    hub: MappingHub = ctx.obj["hub"]
    report = run_integrity_checks(hub, validate_oscal_exports=not skip_oscal)
    console.print(
        f"Checked {report.checked_mappings} mappings, {report.checked_baselines} baselines, "
        f"{report.checked_oscal_files} OSCAL files."
    )
    console.print(f"Errors: [bold]{len(report.errors)}[/bold] | Warnings: [bold]{len(report.warnings)}[/bold]")
    for w in report.warnings[:20]:
        console.print(f"  [yellow]WARN:[/yellow] {w}")
    for e in report.errors[:50]:
        console.print(f"  [red]ERROR:[/red] {e}")
    if strict and not report.ok:
        sys.exit(1)


@main.command("export")
@click.option(
    "--output-dir",
    type=click.Path(file_okay=False, path_type=Path),
    default=None,
    help="Target directory for oscal/, csv/, xlsx/, markdown/ exports.",
)
@click.pass_context
def export_cmd(ctx: click.Context, output_dir: Path | None) -> None:
    """Export all mapping datasets to OSCAL v1.2.3, CSV, XLSX, and Markdown."""
    hub: MappingHub = ctx.obj["hub"]
    out = output_dir or (hub.data_dir / "exports")
    oscal_files = export_oscal(hub.records, hub.frameworks, out / "oscal")
    csv_files = export_csv(hub.records, out / "csv")
    xlsx_file = export_xlsx(hub.records, hub.frameworks, out / "xlsx" / "nist-800-53-mapping-hub.xlsx")
    md_files = export_markdown(hub.records, hub.frameworks, out / "markdown")
    console.print(
        f"Exported {len(oscal_files)} OSCAL, {len(csv_files)} CSV, 1 XLSX ({xlsx_file.name}), "
        f"and {len(md_files)} Markdown files to {out}."
    )
