"""Data-integrity, provenance, duplicate, and OSCAL v1.2.3 schema validation checks."""

from __future__ import annotations

import csv
import json
from dataclasses import dataclass, field

from .engine import MappingHub
from .models import (
    VALID_CONFIDENCE_LEVELS,
    VALID_GRANULARITIES,
    VALID_PROVENANCE_CLASSES,
    VALID_RELATIONSHIPS,
)
from .oscal import CUSTOM_PROP_NS, validate_oscal_mapping_document


@dataclass
class IntegrityReport:
    """Structured result of full repository data-integrity validation."""

    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    checked_mappings: int = 0
    checked_oscal_files: int = 0
    checked_baselines: int = 0

    @property
    def ok(self) -> bool:
        return len(self.errors) == 0


def run_integrity_checks(hub: MappingHub, validate_oscal_exports: bool = True) -> IntegrityReport:
    """Run all institutional data-integrity checks against the hub."""
    report = IntegrityReport()

    for bname, bdata in sorted(hub.baselines.items()):
        report.checked_baselines += 1
        seen_b: set[str] = set()
        for cid in bdata.get("controls", []):
            if cid not in hub.controls:
                report.errors.append(f"Baseline '{bname}' references dangling control ID '{cid}'")
            if cid in seen_b:
                report.errors.append(f"Baseline '{bname}' has duplicate control ID '{cid}'")
            seen_b.add(cid)

    seen_mapping_ids: set[str] = set()
    seen_tuples: set[tuple[str, str, str]] = set()

    for rec in hub.records:
        report.checked_mappings += 1

        if rec.mapping_id in seen_mapping_ids:
            report.errors.append(f"Duplicate mapping_id '{rec.mapping_id}'")
        seen_mapping_ids.add(rec.mapping_id)

        tup = (rec.framework_id, rec.source_control_id, rec.target_sp800_53_id)
        if tup in seen_tuples:
            report.errors.append(
                f"Duplicate mapping tuple ({rec.framework_id}, {rec.source_control_id} -> {rec.target_sp800_53_id})"
            )
        seen_tuples.add(tup)

        if rec.target_granularity not in VALID_GRANULARITIES:
            report.errors.append(
                f"{rec.mapping_id}: invalid target_granularity '{rec.target_granularity}'"
            )
        elif rec.target_granularity == "control-family":
            if rec.target_sp800_53_id not in hub.families:
                report.errors.append(
                    f"{rec.mapping_id}: dangling SP 800-53 family ID '{rec.target_sp800_53_id}'"
                )
        else:
            if rec.target_sp800_53_id not in hub.controls:
                report.errors.append(
                    f"{rec.mapping_id}: dangling SP 800-53 control ID '{rec.target_sp800_53_id}'"
                )
            elif hub.controls[rec.target_sp800_53_id].status == "withdrawn":
                if rec.provenance_class == "curated":
                    report.errors.append(
                        f"{rec.mapping_id}: curated mapping targets withdrawn SP 800-53 control '{rec.target_sp800_53_id}'"
                    )
                else:
                    report.warnings.append(
                        f"{rec.mapping_id}: official upstream mapping references withdrawn control '{rec.target_sp800_53_id}'"
                    )

        if rec.relationship not in VALID_RELATIONSHIPS:
            report.errors.append(f"{rec.mapping_id}: invalid relationship '{rec.relationship}'")
        if rec.provenance_class not in VALID_PROVENANCE_CLASSES:
            report.errors.append(
                f"{rec.mapping_id}: invalid provenance_class '{rec.provenance_class}'"
            )
        if rec.confidence not in VALID_CONFIDENCE_LEVELS:
            report.errors.append(f"{rec.mapping_id}: invalid confidence '{rec.confidence}'")
        if not rec.source_document or not rec.source_version or not rec.retrieved_date:
            report.errors.append(f"{rec.mapping_id}: incomplete provenance metadata")
        if not rec.rationale.strip():
            report.errors.append(f"{rec.mapping_id}: missing rationale")

    if validate_oscal_exports:
        oscal_dir = hub.data_dir / "exports" / "oscal"
        if not hub.schema_path.exists():
            report.errors.append(f"OSCAL schema missing at {hub.schema_path}")
        elif not oscal_dir.is_dir():
            report.errors.append(f"OSCAL export directory missing at {oscal_dir}")
        else:
            oscal_files = sorted(oscal_dir.glob("*.json"))
            if not oscal_files:
                report.errors.append(f"No OSCAL mapping-collection JSON files found in {oscal_dir}")
            for ofile in oscal_files:
                report.checked_oscal_files += 1
                with ofile.open("r", encoding="utf-8") as f:
                    doc = json.load(f)
                errs = validate_oscal_mapping_document(doc, hub.schema_path)
                for e in errs:
                    report.errors.append(f"OSCAL schema error in {ofile.name}: {e}")

    _check_equivalence_uniqueness(hub, report)
    _check_export_consistency(hub, report)
    return report


def _check_equivalence_uniqueness(hub: MappingHub, report: IntegrityReport) -> None:
    """A curated control cannot be equivalent to several distinct controls on the other side."""
    by_source: dict[tuple[str, str], set[str]] = {}
    by_target: dict[tuple[str, str], set[str]] = {}
    for rec in hub.records:
        if rec.provenance_class != "curated" or rec.relationship not in ("equivalent-to", "equal"):
            continue
        by_source.setdefault((rec.framework_id, rec.source_control_id), set()).add(rec.target_sp800_53_id)
        by_target.setdefault((rec.framework_id, rec.target_sp800_53_id), set()).add(rec.source_control_id)
    for (fw, sid), targets in sorted(by_source.items()):
        if len(targets) > 1:
            report.errors.append(
                f"{fw} {sid}: marked equivalent-to multiple SP 800-53 controls ({', '.join(sorted(targets))})"
            )
    for (fw, tid), sources in sorted(by_target.items()):
        if len(sources) > 1:
            report.errors.append(
                f"{fw} -> {tid}: multiple source controls marked equivalent-to it ({', '.join(sorted(sources))})"
            )


def _walk_props(node: object) -> list[dict]:
    found: list[dict] = []
    if isinstance(node, dict):
        for key, value in node.items():
            if key == "props" and isinstance(value, list):
                found.extend(p for p in value if isinstance(p, dict))
            found.extend(_walk_props(value))
    elif isinstance(node, list):
        for item in node:
            found.extend(_walk_props(item))
    return found


def _check_export_consistency(hub: MappingHub, report: IntegrityReport) -> None:
    """Check that committed CSV and OSCAL exports match the canonical mapping records."""
    expected = {r.mapping_id: r for r in hub.records}
    csv_path = hub.data_dir / "exports" / "csv" / "all-mappings.csv"
    if not csv_path.exists():
        report.errors.append(f"Combined CSV export missing at {csv_path}")
    else:
        with csv_path.open('r', encoding='utf-8', newline='') as f:
            rows = list(csv.DictReader(f))
        seen = set()
        for row in rows:
            mid = row.get("mapping_id", "")
            seen.add(mid)
            rec = expected.get(mid)
            if rec is None:
                report.errors.append(f"CSV export contains unknown mapping_id '{mid}'")
                continue
            for col in ("source_control_id", "target_sp800_53_id", "relationship", "confidence", "rationale"):
                if row.get(col) != getattr(rec, col):
                    report.errors.append(f"CSV export out of date for {mid}: column '{col}' differs")
        for mid in sorted(set(expected) - seen):
            report.errors.append(f"CSV export missing mapping_id '{mid}'")

    oscal_dir = hub.data_dir / "exports" / "oscal"
    if not oscal_dir.is_dir():
        return
    oscal_ids: set[str] = set()
    for ofile in sorted(oscal_dir.glob("*.json")):
        with ofile.open('r', encoding='utf-8') as f:
            mc = json.load(f).get("mapping-collection", {})
        mappings = mc.get("mappings", [])
        if isinstance(mappings, list) and len(mappings) == 1:
            report.errors.append(
                f"{ofile.name}: a one-item 'mappings' array is rejected by oscal-cli 3.2.0; emit the single mapping as an object"
            )
        entries = mappings if isinstance(mappings, list) else [mappings]
        for prop in _walk_props(mc):
            if prop.get("ns") != CUSTOM_PROP_NS:
                report.errors.append(
                    f"{ofile.name}: custom property '{prop.get('name')}' lacks the namespace {CUSTOM_PROP_NS}"
                )
                break
        for entry in entries:
            for m in entry.get("maps", []):
                for src in m.get("sources", []):
                    oscal_ids.add(src.get("id-ref", ""))
    known_sources = {r.source_control_id for r in hub.records}
    known_sources |= {"SP_800_171_" + s for s in known_sources}
    for sid in sorted(oscal_ids - known_sources):
        report.errors.append(f"OSCAL exports reference unknown source id '{sid}'")
