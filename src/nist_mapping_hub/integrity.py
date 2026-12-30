"""Data-integrity, provenance, duplicate, and OSCAL v1.2.3 schema validation checks."""

from __future__ import annotations

import json
from dataclasses import dataclass, field

from .engine import MappingHub
from .models import (
    VALID_CONFIDENCE_LEVELS,
    VALID_GRANULARITIES,
    VALID_PROVENANCE_CLASSES,
    VALID_RELATIONSHIPS,
)
from .oscal import validate_oscal_mapping_document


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

    return report
