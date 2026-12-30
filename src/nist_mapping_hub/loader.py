"""Data loaders for catalog indexes, baselines, version diffs, and mapping files."""

from __future__ import annotations

import json
import os
import re
from pathlib import Path
from typing import Any

from .models import ControlInfo, MappingRecord, Provenance, VersionDiffEntry


class DataNotFoundError(FileNotFoundError):
    """Raised when the hub data directory cannot be located."""


def default_repo_root() -> Path:
    """Locate the repository root containing the data/ directory.

    Search order: the ``NIST_MAP_ROOT`` environment variable, the source checkout that
    contains this package, the data bundled inside an installed wheel, then the current
    working directory.
    """
    env_root = os.environ.get("NIST_MAP_ROOT")
    if env_root:
        return Path(env_root)
    here = Path(__file__).resolve()
    for parent in [here.parent, *here.parents]:
        if (parent / "data" / "catalog").is_dir():
            return parent
    bundled = here.parent / "_bundle"
    if (bundled / "data" / "catalog").is_dir():
        return bundled
    if (Path.cwd() / "data" / "catalog").is_dir():
        return Path.cwd()
    raise DataNotFoundError(
        "Could not locate the mapping hub data. Run from a repository checkout, set "
        "NIST_MAP_ROOT, or pass --repo-root."
    )


def normalize_sp800_53_id(raw_id: str) -> str:
    """Normalize any SP 800-53 control ID variant into canonical OSCAL lowercase form.

    Examples:
      'AC-01' -> 'ac-1'
      'AC-2(1)' -> 'ac-2.1'
      'AC-02(03)' -> 'ac-2.3'
      'ac-2.1' -> 'ac-2.1'
      'IA' -> 'ia'
    """
    s = raw_id.strip().lower()
    if re.fullmatch(r"[a-z]{2}", s):
        return s
    m = re.fullmatch(r"([a-z]{2})-0*(\d+)\s*\(\s*0*(\d+)\s*\)", s)
    if m:
        return f"{m.group(1)}-{int(m.group(2))}.{int(m.group(3))}"
    m = re.fullmatch(r"([a-z]{2})-0*(\d+)\.0*(\d+)", s)
    if m:
        return f"{m.group(1)}-{int(m.group(2))}.{int(m.group(3))}"
    m = re.fullmatch(r"([a-z]{2})-0*(\d+)", s)
    if m:
        return f"{m.group(1)}-{int(m.group(2))}"
    return s


def format_display_sp800_53_id(oscal_id: str) -> str:
    """Format canonical OSCAL ID ('ac-2.1') as human-readable NIST ID ('AC-2(1)')."""
    s = oscal_id.strip().lower()
    if re.fullmatch(r"[a-z]{2}", s):
        return s.upper()
    m = re.fullmatch(r"([a-z]{2})-(\d+)\.(\d+)", s)
    if m:
        return f"{m.group(1).upper()}-{m.group(2)}({m.group(3)})"
    m = re.fullmatch(r"([a-z]{2})-(\d+)", s)
    if m:
        return f"{m.group(1).upper()}-{m.group(2)}"
    return oscal_id.upper()


def load_catalog_index(data_dir: Path) -> tuple[dict[str, ControlInfo], dict[str, str], dict[str, Any]]:
    """Load the SP 800-53 Rev 5 catalog index (controls, families, metadata)."""
    path = data_dir / "catalog" / "sp800-53-rev5.2.0-index.json"
    with path.open("r", encoding="utf-8") as f:
        raw = json.load(f)
    controls: dict[str, ControlInfo] = {}
    for item in raw["controls"]:
        ci = ControlInfo(
            id=item["id"],
            display_id=item["display_id"],
            title=item["title"],
            family_id=item["family_id"],
            family_title=item["family_title"],
            status=item.get("status", "active"),
            is_enhancement=item.get("is_enhancement", False),
        )
        controls[ci.id] = ci
    families: dict[str, str] = {f["id"]: f["title"] for f in raw["families"]}
    return controls, families, raw.get("metadata", {})


def load_baselines(data_dir: Path) -> dict[str, dict[str, Any]]:
    """Load all SP 800-53B and FedRAMP Rev 5 baselines."""
    baselines: dict[str, dict[str, Any]] = {}
    for fn in ("sp800-53b-baselines.json", "fedramp-rev5-baselines.json"):
        path = data_dir / "catalog" / fn
        if not path.exists():
            continue
        with path.open("r", encoding="utf-8") as f:
            raw = json.load(f)
        for key, bdata in raw.get("baselines", {}).items():
            baselines[key] = bdata
    return baselines


def load_version_diff(data_dir: Path) -> list[VersionDiffEntry]:
    """Load the official NIST SP 800-53 Rev 4 -> Rev 5 diff dataset."""
    path = data_dir / "catalog" / "sp800-53-r4-to-r5-diff.json"
    if not path.exists():
        return []
    with path.open("r", encoding="utf-8") as f:
        raw = json.load(f)
    return [
        VersionDiffEntry(
            control_id=e["control_id"],
            oscal_id=e["oscal_id"],
            title=e["title"],
            change_type=e["change_type"],
            substantive_change=bool(e["substantive_change"]),
            changed_elements=e.get("changed_elements", ""),
            change_details=e.get("change_details", ""),
            baselines_rev5=list(e.get("baselines_rev5", [])),
        )
        for e in raw.get("entries", [])
    ]


def load_mapping_datasets(
    data_dir: Path,
    include_official: bool = True,
    include_curated: bool = True,
) -> tuple[list[MappingRecord], dict[str, dict[str, Any]]]:
    """Load all canonical mapping records and framework-level metadata."""
    records: list[MappingRecord] = []
    frameworks: dict[str, dict[str, Any]] = {}

    subdirs: list[tuple[str, bool]] = [
        ("official", include_official),
        ("curated", include_curated),
    ]
    for sub, enabled in subdirs:
        if not enabled:
            continue
        folder = data_dir / "mappings" / sub
        if not folder.is_dir():
            continue
        for path in sorted(folder.glob("*.json")):
            with path.open("r", encoding="utf-8") as f:
                raw = json.load(f)
            fw = raw["framework"]
            prov = raw["provenance"]
            fw_id = fw["id"]
            frameworks[fw_id] = {
                "framework": fw,
                "provenance": Provenance(**prov),
                "file": str(path),
                "count": len(raw["mappings"]),
            }
            for m in raw["mappings"]:
                records.append(
                    MappingRecord(
                        mapping_id=m["mapping_id"],
                        framework_id=fw_id,
                        framework_name=fw["name"],
                        framework_version=fw["version"],
                        source_control_id=m["source_control_id"],
                        source_control_title=m["source_control_title"],
                        target_sp800_53_id=m["target_sp800_53_id"],
                        target_granularity=m.get("target_granularity", "control"),
                        relationship=m["relationship"],
                        provenance_class=prov["provenance_class"],
                        confidence=m["confidence"],
                        source_document=prov["source_document"],
                        source_version=prov["source_version"],
                        source_url=prov["source_url"],
                        retrieved_date=prov["retrieved_date"],
                        rationale=m["rationale"],
                        notes=m.get("notes", ""),
                    )
                )
    return records, frameworks
