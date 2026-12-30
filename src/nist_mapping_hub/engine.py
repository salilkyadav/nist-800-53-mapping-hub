"""Core query, transitive mapping, baseline gap, version diff, and evidence-reuse engine."""

from __future__ import annotations

from collections import defaultdict
from pathlib import Path
from typing import Any

from .loader import (
    DataNotFoundError,
    default_repo_root,
    load_baselines,
    load_catalog_index,
    load_mapping_datasets,
    load_version_diff,
    normalize_sp800_53_id,
)
from .models import (
    BaselineCoverageReport,
    ControlInfo,
    EvidenceReuseRow,
    MappingRecord,
    TransitiveMapping,
    VersionDiffEntry,
)


def _invert_relationship(rel: str) -> str:
    """Invert a relationship's direction (target -> source becomes source -> target)."""
    if rel == "subset-of":
        return "superset-of"
    if rel == "superset-of":
        return "subset-of"
    return rel


def _derive_relationship(hop1: str, hop2: str) -> str:
    """Conservatively combine two OLIR/OSCAL relationship types across a hub hop.

    hop1 is read as ``A <hop1> H`` and hop2 as ``B <hop2> H``; the result describes ``A ? B``.
    Because hop2 is recorded from B toward the hub, its direction is inverted before composing
    (e.g., A equivalent-to H and B subset-of H yields A superset-of B).
    """
    hop2 = _invert_relationship(hop2)
    equiv = {"equivalent-to", "equal"}
    if hop1 == "subset-of" and hop2 == "subset-of":
        return "subset-of"
    if hop1 == "superset-of" and hop2 == "superset-of":
        return "superset-of"
    if hop1 in equiv and hop2 in equiv:
        return "equivalent-to"
    if hop1 in equiv and hop2 == "subset-of":
        return "subset-of"
    if hop1 == "subset-of" and hop2 in equiv:
        return "subset-of"
    if hop1 in equiv and hop2 == "superset-of":
        return "superset-of"
    if hop1 == "superset-of" and hop2 in equiv:
        return "superset-of"
    return "intersects-with"


def _derive_confidence(r1: MappingRecord, r2: MappingRecord) -> str:
    """Transitive mappings are always lower confidence than direct official mappings."""
    if (
        r1.provenance_class == "official"
        and r2.provenance_class == "official"
        and r1.confidence == "high"
        and r2.confidence == "high"
    ):
        return "medium"
    return "low"


class MappingHub:
    """Institutional NIST SP 800-53 Rev 5 control-mapping hub."""

    def __init__(
        self,
        repo_root: Path | None = None,
        include_official: bool = True,
        include_curated: bool = True,
    ) -> None:
        self.repo_root = Path(repo_root) if repo_root else default_repo_root()
        if not (self.repo_root / "data" / "catalog").is_dir():
            raise DataNotFoundError(
                f"No mapping hub data found under '{self.repo_root}'. "
                "Pass --repo-root pointing at a repository checkout."
            )
        self.data_dir = self.repo_root / "data"
        self.schema_path = self.repo_root / "schemas" / "v1.2.3" / "oscal_mapping_schema.json"

        self.controls, self.families, self.catalog_metadata = load_catalog_index(self.data_dir)
        self.baselines = load_baselines(self.data_dir)
        self.version_diffs = load_version_diff(self.data_dir)
        self.records, self.frameworks = load_mapping_datasets(
            self.data_dir,
            include_official=include_official,
            include_curated=include_curated,
        )

        self._by_sp800_53: dict[str, list[MappingRecord]] = defaultdict(list)
        self._by_family: dict[str, list[MappingRecord]] = defaultdict(list)
        self._by_fw_control: dict[tuple[str, str], list[MappingRecord]] = defaultdict(list)
        self._by_framework: dict[str, list[MappingRecord]] = defaultdict(list)

        for rec in self.records:
            self._by_framework[rec.framework_id].append(rec)
            self._by_fw_control[(rec.framework_id.lower(), rec.source_control_id.lower())].append(rec)
            if rec.target_granularity == "control-family":
                self._by_family[rec.target_sp800_53_id].append(rec)
            else:
                self._by_sp800_53[rec.target_sp800_53_id].append(rec)

        self._control_baselines: dict[str, list[str]] = defaultdict(list)
        for bname, bdata in sorted(self.baselines.items()):
            for cid in bdata.get("controls", []):
                self._control_baselines[cid].append(bname)

    def get_control(self, control_id: str) -> ControlInfo | None:
        return self.controls.get(normalize_sp800_53_id(control_id))

    def lookup_by_sp800_53(
        self,
        control_id: str,
        framework_id: str | None = None,
        include_curated: bool = True,
        include_family_matches: bool = True,
    ) -> list[MappingRecord]:
        """Look up all external framework controls mapped to an SP 800-53 Rev 5 control or family."""
        norm = normalize_sp800_53_id(control_id)
        results: list[MappingRecord] = []

        if norm in self.families:
            results.extend(self._by_family.get(norm, []))
            for cid, cinfo in self.controls.items():
                if cinfo.family_id == norm:
                    results.extend(self._by_sp800_53.get(cid, []))
        else:
            results.extend(self._by_sp800_53.get(norm, []))
            if include_family_matches and norm in self.controls:
                fam = self.controls[norm].family_id
                results.extend(self._by_family.get(fam, []))

        if framework_id:
            fw_lower = framework_id.lower()
            results = [r for r in results if r.framework_id.lower() == fw_lower]
        if not include_curated:
            results = [r for r in results if r.provenance_class == "official"]
        return results

    def lookup_by_framework(
        self,
        framework_id: str,
        control_id: str,
        include_curated: bool = True,
    ) -> list[MappingRecord]:
        """Look up all SP 800-53 Rev 5 controls mapped from an external framework control."""
        key = (framework_id.strip().lower(), control_id.strip().lower())
        results = list(self._by_fw_control.get(key, []))
        # Prefix matching is opt-in via a trailing '*', e.g. 'A.5.*' lists every A.5.x control.
        if not results and key[1].endswith("*"):
            prefix = key[1][:-1]
            results = [
                r
                for r in self._by_framework.get(framework_id.strip().lower(), [])
                if r.source_control_id.lower().startswith(prefix)
            ]
        if not include_curated:
            results = [r for r in results if r.provenance_class == "official"]
        return results

    def transitive_map(
        self,
        source_framework: str,
        target_framework: str,
        source_control_id: str | None = None,
        include_curated: bool = True,
    ) -> list[TransitiveMapping]:
        """Derive two-hop transitive mappings via the SP 800-53 Rev 5 hub.

        Only control-level SP 800-53 targets are joined to prevent noisy family-level fan-out.
        Every result is explicitly flagged provenance_class='derived' with capped confidence.
        """
        src_fw = source_framework.strip().lower()
        tgt_fw = target_framework.strip().lower()
        if src_fw == tgt_fw:
            return []

        src_recs = [
            r
            for r in self._by_framework.get(src_fw, [])
            if r.target_granularity == "control"
            and (include_curated or r.provenance_class == "official")
            and (
                source_control_id is None
                or r.source_control_id.lower() == source_control_id.strip().lower()
            )
        ]

        tgt_by_hub: dict[str, list[MappingRecord]] = defaultdict(list)
        for r in self._by_framework.get(tgt_fw, []):
            if r.target_granularity == "control" and (
                include_curated or r.provenance_class == "official"
            ):
                tgt_by_hub[r.target_sp800_53_id].append(r)

        derived: list[TransitiveMapping] = []
        seen: set[tuple[str, str, str]] = set()
        for r1 in src_recs:
            hub_id = r1.target_sp800_53_id
            for r2 in tgt_by_hub.get(hub_id, []):
                dedup_key = (r1.source_control_id, hub_id, r2.source_control_id)
                if dedup_key in seen:
                    continue
                seen.add(dedup_key)
                derived.append(
                    TransitiveMapping(
                        source_framework=r1.framework_id,
                        source_control_id=r1.source_control_id,
                        source_control_title=r1.source_control_title,
                        via_sp800_53_id=hub_id,
                        target_framework=r2.framework_id,
                        target_control_id=r2.source_control_id,
                        target_control_title=r2.source_control_title,
                        hop1_relationship=r1.relationship,
                        hop2_relationship=r2.relationship,
                        derived_relationship=_derive_relationship(r1.relationship, r2.relationship),
                        provenance_class="derived",
                        confidence=_derive_confidence(r1, r2),
                        hop1_provenance_class=r1.provenance_class,
                        hop2_provenance_class=r2.provenance_class,
                    )
                )
        return derived

    def baseline_coverage(
        self,
        baseline_name: str,
        framework_id: str,
        include_curated: bool = True,
    ) -> BaselineCoverageReport:
        """Analyze coverage and gaps of a framework against an SP 800-53B or FedRAMP baseline."""
        if baseline_name not in self.baselines:
            available = ", ".join(sorted(self.baselines))
            raise ValueError(f"Unknown baseline '{baseline_name}'. Available: {available}")
        fw_lower = framework_id.strip().lower()
        if fw_lower not in self.frameworks:
            available = ", ".join(sorted(self.frameworks))
            raise ValueError(f"Unknown framework '{framework_id}'. Available: {available}")

        baseline_controls: list[str] = self.baselines[baseline_name]["controls"]
        fw_recs = [
            r
            for r in self._by_framework.get(fw_lower, [])
            if include_curated or r.provenance_class == "official"
        ]
        direct_targets = {r.target_sp800_53_id for r in fw_recs if r.target_granularity == "control"}
        family_targets = {
            r.target_sp800_53_id for r in fw_recs if r.target_granularity == "control-family"
        }

        directly_mapped: list[str] = []
        family_only: list[str] = []
        unmapped: list[str] = []
        by_family: dict[str, dict[str, int]] = defaultdict(
            lambda: {"total": 0, "direct": 0, "family_only": 0, "unmapped": 0}
        )

        for cid in baseline_controls:
            fam = self.controls[cid].family_id if cid in self.controls else cid.split("-")[0]
            by_family[fam]["total"] += 1
            if cid in direct_targets:
                directly_mapped.append(cid)
                by_family[fam]["direct"] += 1
            elif fam in family_targets:
                family_only.append(cid)
                by_family[fam]["family_only"] += 1
            else:
                unmapped.append(cid)
                by_family[fam]["unmapped"] += 1

        return BaselineCoverageReport(
            baseline_name=baseline_name,
            framework_id=fw_lower,
            include_curated=include_curated,
            total_baseline_controls=len(baseline_controls),
            directly_mapped_controls=directly_mapped,
            family_only_mapped_controls=family_only,
            unmapped_controls=unmapped,
            by_family=dict(sorted(by_family.items())),
        )

    def version_diff(
        self,
        change_type: str | None = None,
        substantive_only: bool = False,
        family: str | None = None,
        control_id: str | None = None,
    ) -> list[VersionDiffEntry]:
        """Filter official NIST SP 800-53 Rev 4 -> Rev 5 control changes."""
        entries = self.version_diffs
        if control_id:
            norm = normalize_sp800_53_id(control_id)
            entries = [e for e in entries if e.oscal_id == norm]
        if family:
            fam = family.strip().lower()
            entries = [e for e in entries if e.oscal_id.startswith(f"{fam}-")]
        if change_type:
            ct = change_type.strip().lower()
            entries = [e for e in entries if e.change_type.lower() == ct]
        if substantive_only:
            entries = [e for e in entries if e.substantive_change]
        return entries

    def evidence_reuse_matrix(
        self,
        baseline_name: str | None = None,
        min_frameworks: int = 2,
        include_curated: bool = True,
    ) -> list[EvidenceReuseRow]:
        """Generate an evidence-reuse matrix showing SP 800-53 controls mapped across multiple frameworks."""
        allowed_controls: set[str] | None = None
        if baseline_name:
            if baseline_name not in self.baselines:
                raise ValueError(f"Unknown baseline '{baseline_name}'.")
            allowed_controls = set(self.baselines[baseline_name]["controls"])

        rows: list[EvidenceReuseRow] = []
        for cid, cinfo in sorted(self.controls.items()):
            if allowed_controls is not None and cid not in allowed_controls:
                continue
            recs = [
                r
                for r in self._by_sp800_53.get(cid, [])
                if include_curated or r.provenance_class == "official"
            ]
            if not recs:
                continue
            fw_map: dict[str, list[str]] = defaultdict(list)
            for r in recs:
                if r.source_control_id not in fw_map[r.framework_id]:
                    fw_map[r.framework_id].append(r.source_control_id)
            if len(fw_map) < min_frameworks:
                continue
            rows.append(
                EvidenceReuseRow(
                    sp800_53_id=cid,
                    sp800_53_title=cinfo.title,
                    family_id=cinfo.family_id,
                    baselines=self._control_baselines.get(cid, []),
                    framework_mappings={k: sorted(v) for k, v in sorted(fw_map.items())},
                    framework_count=len(fw_map),
                    total_mappings=sum(len(v) for v in fw_map.values()),
                )
            )
        rows.sort(key=lambda r: (-r.framework_count, -r.total_mappings, r.sp800_53_id))
        return rows

    def summary(self) -> dict[str, Any]:
        """Return repository-level statistics for CLI info and reports."""
        official_count = sum(1 for r in self.records if r.provenance_class == "official")
        curated_count = sum(1 for r in self.records if r.provenance_class == "curated")
        return {
            "catalog_version": self.catalog_metadata.get("version", "5.2.0"),
            "families": len(self.families),
            "controls_total": len(self.controls),
            "controls_active": sum(1 for c in self.controls.values() if c.status != "withdrawn"),
            "controls_withdrawn": sum(1 for c in self.controls.values() if c.status == "withdrawn"),
            "baselines": {k: len(v["controls"]) for k, v in sorted(self.baselines.items())},
            "frameworks": {
                k: {
                    "name": v["framework"]["name"],
                    "version": v["framework"]["version"],
                    "provenance_class": v["provenance"].provenance_class,
                    "mappings": v["count"],
                }
                for k, v in sorted(self.frameworks.items())
            },
            "total_mappings": len(self.records),
            "official_mappings": official_count,
            "curated_mappings": curated_count,
            "version_diff_entries": len(self.version_diffs),
        }
