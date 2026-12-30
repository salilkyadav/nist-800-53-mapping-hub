"""Core data models for NIST SP 800-53 Rev 5 control mappings and provenance."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any

VALID_RELATIONSHIPS = frozenset(
    {
        "equivalent-to",
        "equal",
        "subset-of",
        "superset-of",
        "intersects-with",
        "no-relationship",
    }
)

VALID_PROVENANCE_CLASSES = frozenset({"official", "curated"})
VALID_CONFIDENCE_LEVELS = frozenset({"high", "medium", "low"})
VALID_GRANULARITIES = frozenset({"control", "control-family"})


@dataclass(frozen=True)
class ControlInfo:
    """Authoritative NIST SP 800-53 control metadata."""

    id: str
    display_id: str
    title: str
    family_id: str
    family_title: str
    status: str = "active"
    is_enhancement: bool = False

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class Provenance:
    """Audit-grade provenance metadata for a mapping dataset or record."""

    source_document: str
    source_version: str
    source_url: str
    retrieved_date: str
    provenance_class: str  # "official" | "curated"
    authority: str
    license: str
    method: str = "human"  # "human" | "automation" | "hybrid"
    matching_rationale: str = "functional"  # "syntactic" | "semantic" | "functional"

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class MappingRecord:
    """A single traceable mapping between an external framework control and SP 800-53 Rev 5."""

    mapping_id: str
    framework_id: str
    framework_name: str
    framework_version: str
    source_control_id: str
    source_control_title: str
    target_sp800_53_id: str
    target_granularity: str  # "control" | "control-family"
    relationship: str  # OLIR/OSCAL vocabulary
    provenance_class: str  # "official" | "curated"
    confidence: str  # "high" | "medium" | "low"
    source_document: str
    source_version: str
    source_url: str
    retrieved_date: str
    rationale: str
    notes: str = ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class TransitiveMapping:
    """A derived two-hop mapping (Framework A -> SP 800-53 Rev 5 -> Framework B)."""

    source_framework: str
    source_control_id: str
    source_control_title: str
    via_sp800_53_id: str
    target_framework: str
    target_control_id: str
    target_control_title: str
    hop1_relationship: str
    hop2_relationship: str
    derived_relationship: str
    provenance_class: str  # always "derived"
    confidence: str  # always "low" or "medium" (capped below direct mappings)
    hop1_provenance_class: str
    hop2_provenance_class: str
    warning: str = (
        "Derived transitive mapping via NIST SP 800-53 Rev 5 hub. "
        "Requires SME validation before audit reliance."
    )

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class BaselineCoverageReport:
    """Gap and coverage analysis of a framework against an SP 800-53 baseline."""

    baseline_name: str
    framework_id: str
    include_curated: bool
    total_baseline_controls: int
    directly_mapped_controls: list[str] = field(default_factory=list)
    family_only_mapped_controls: list[str] = field(default_factory=list)
    unmapped_controls: list[str] = field(default_factory=list)
    by_family: dict[str, dict[str, int]] = field(default_factory=dict)

    @property
    def direct_coverage_pct(self) -> float:
        if not self.total_baseline_controls:
            return 0.0
        return round(100.0 * len(self.directly_mapped_controls) / self.total_baseline_controls, 2)

    @property
    def effective_coverage_pct(self) -> float:
        if not self.total_baseline_controls:
            return 0.0
        covered = len(self.directly_mapped_controls) + len(self.family_only_mapped_controls)
        return round(100.0 * covered / self.total_baseline_controls, 2)

    def to_dict(self) -> dict[str, Any]:
        data = asdict(self)
        data["direct_coverage_pct"] = self.direct_coverage_pct
        data["effective_coverage_pct"] = self.effective_coverage_pct
        return data


@dataclass(frozen=True)
class VersionDiffEntry:
    """Official NIST SP 800-53 Rev 4 -> Rev 5 control change record."""

    control_id: str
    oscal_id: str
    title: str
    change_type: str  # "new" | "modified" | "withdrawn" | "editorial" | "unchanged"
    substantive_change: bool
    changed_elements: str
    change_details: str
    baselines_rev5: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass(frozen=True)
class EvidenceReuseRow:
    """Evidence-reuse matrix row showing all frameworks satisfied by one SP 800-53 control."""

    sp800_53_id: str
    sp800_53_title: str
    family_id: str
    baselines: list[str]
    framework_mappings: dict[str, list[str]]
    framework_count: int
    total_mappings: int

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)
