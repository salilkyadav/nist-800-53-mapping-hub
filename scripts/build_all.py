#!/usr/bin/env python3
"""Reproducible builder for all canonical catalogs, official/curated mappings, exports, and HTML explorer."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from typing import Any

import openpyxl

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

from curated_definitions import (  # noqa: E402
    AI_RMF_1_0_CATEGORY_DEFAULTS,
    AI_RMF_1_0_SUBCATEGORY_OVERRIDES,
    ISO_27001_2022_MAPPINGS,
    ISO_42001_2023_MAPPINGS,
)
from nist_mapping_hub.engine import MappingHub  # noqa: E402
from nist_mapping_hub.exporters import (  # noqa: E402
    export_csv,
    export_markdown,
    export_oscal,
    export_xlsx,
)
from nist_mapping_hub.integrity import run_integrity_checks  # noqa: E402
from nist_mapping_hub.loader import (  # noqa: E402
    format_display_sp800_53_id,
    normalize_sp800_53_id,
)

SOURCES = ROOT / ".sources"
DATA = ROOT / "data"
RETRIEVED_DATE = "2026-12-30"


def write_json(path: Path, obj: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2) + "\n", encoding="utf-8")


def build_catalog_indexes() -> tuple[dict[str, dict[str, Any]], set[str]]:
    """Build compact authoritative SP 800-53 Rev 5.2.0 and Rev 4 catalog indexes from NIST OSCAL."""
    with (SOURCES / "oscal_sp800-53_rev5_catalog.json").open("r", encoding="utf-8") as f:
        cat5 = json.load(f)["catalog"]

    families = []
    controls_list = []
    controls_by_id: dict[str, dict[str, Any]] = {}
    family_ids: set[str] = set()

    for g in cat5.get("groups", []):
        fid = g["id"].lower()
        ftitle = g["title"]
        family_ids.add(fid)
        families.append({"id": fid, "title": ftitle})
        for c in g.get("controls", []):
            status = next((p["value"] for p in c.get("props", []) if p.get("name") == "status"), "active")
            rec = {
                "id": c["id"].lower(),
                "display_id": format_display_sp800_53_id(c["id"]),
                "title": c["title"],
                "family_id": fid,
                "family_title": ftitle,
                "status": status,
                "is_enhancement": False,
            }
            controls_list.append(rec)
            controls_by_id[rec["id"]] = rec
            for enh in c.get("controls", []):
                estatus = next((p["value"] for p in enh.get("props", []) if p.get("name") == "status"), "active")
                erec = {
                    "id": enh["id"].lower(),
                    "display_id": format_display_sp800_53_id(enh["id"]),
                    "title": enh["title"],
                    "family_id": fid,
                    "family_title": ftitle,
                    "status": estatus,
                    "is_enhancement": True,
                }
                controls_list.append(erec)
                controls_by_id[erec["id"]] = erec

    write_json(
        DATA / "catalog" / "sp800-53-rev5.2.0-index.json",
        {
            "metadata": {
                "title": cat5["metadata"]["title"],
                "version": cat5["metadata"]["version"],
                "last_modified": cat5["metadata"]["last-modified"],
                "source_url": "https://raw.githubusercontent.com/usnistgov/oscal-content/main/nist.gov/SP800-53/rev5/json/NIST_SP-800-53_rev5_catalog-min.json",
                "retrieved_date": RETRIEVED_DATE,
                "license": "Public Domain (U.S. Government / NIST)",
            },
            "families": families,
            "controls": controls_list,
        },
    )

    # Also build compact Rev 4 catalog index
    with (SOURCES / "oscal_sp800-53_rev4_catalog.json").open("r", encoding="utf-8") as f:
        cat4 = json.load(f)["catalog"]
    r4_controls = []
    for g in cat4.get("groups", []):
        fid = g["id"].lower()
        for c in g.get("controls", []):
            r4_controls.append({"id": c["id"].lower(), "title": c["title"], "family_id": fid})
            for enh in c.get("controls", []):
                r4_controls.append({"id": enh["id"].lower(), "title": enh["title"], "family_id": fid})
    write_json(
        DATA / "catalog" / "sp800-53-rev4-index.json",
        {
            "metadata": {
                "title": cat4["metadata"]["title"],
                "version": cat4["metadata"]["version"],
                "source_url": "https://raw.githubusercontent.com/usnistgov/oscal-content/main/nist.gov/SP800-53/rev4/json/NIST_SP-800-53_rev4_catalog-min.json",
                "retrieved_date": RETRIEVED_DATE,
                "license": "Public Domain (U.S. Government / NIST)",
            },
            "controls": r4_controls,
        },
    )
    return controls_by_id, family_ids


def _extract_profile_ids(path: Path) -> list[str]:
    with path.open("r", encoding="utf-8") as f:
        prof = json.load(f)["profile"]
    ids: list[str] = []
    for imp in prof.get("imports", []):
        for ic in imp.get("include-controls", []):
            for cid in ic.get("with-ids", []):
                norm = normalize_sp800_53_id(cid)
                if norm not in ids:
                    ids.append(norm)
    return ids


FEDRAMP_PROVENANCE_NOTE = (
    "FedRAMP Rev 5 baseline profile published by the OSCAL Foundation (OSCAL-Foundation/fedramp-resources), "
    "a community organization, not by FedRAMP/GSA. The control lists match the legacy FedRAMP Rev 5 "
    "Security Controls Baseline workbook (FedRAMP/docs-legacy, marked legacy on 2026-06-23). FedRAMP now "
    "publishes the Consolidated Rules for 2026 (FedRAMP/rules), whose Rev 5 control metadata omits CA-5."
)


def build_baselines() -> None:
    """Build SP 800-53B Rev 5 (official NIST) and FedRAMP Rev 5 (community-hosted OSCAL Foundation) baseline JSON files."""
    sp53b = {}
    for lvl in ("LOW", "MODERATE", "HIGH", "PRIVACY"):
        p = SOURCES / f"oscal_sp800-53_rev5_{lvl}.json"
        ids = _extract_profile_ids(p)
        sp53b[f"sp800-53b-{lvl.lower()}"] = {
            "name": f"NIST SP 800-53B Rev 5 {lvl.title()} Baseline",
            "source_url": f"https://raw.githubusercontent.com/usnistgov/oscal-content/main/nist.gov/SP800-53/rev5/json/NIST_SP-800-53_rev5_{lvl}-baseline_profile-min.json",
            "version": "5.2.0",
            "retrieved_date": RETRIEVED_DATE,
            "provenance_class": "official",
            "controls": ids,
        }
    write_json(DATA / "catalog" / "sp800-53b-baselines.json", {"baselines": sp53b})

    fed = {}
    for lvl in ("LOW", "MODERATE", "HIGH", "LI-SaaS"):
        p = SOURCES / "fedramp" / f"FedRAMP_rev5_{lvl}-baseline_profile.json"
        with p.open("r", encoding="utf-8") as f:
            meta = json.load(f)["profile"]["metadata"]
        ids = _extract_profile_ids(p)
        key = f"fedramp-rev5-{lvl.lower()}"
        fed[key] = {
            "name": f"FedRAMP Rev 5 {lvl} Baseline",
            "source_url": f"https://raw.githubusercontent.com/OSCAL-Foundation/fedramp-resources/main/baselines/rev5/json/FedRAMP_rev5_{lvl}-baseline_profile.json",
            "version": meta.get("version", "fedramp-rev5"),
            "last_modified": meta.get("last-modified", ""),
            "retrieved_date": RETRIEVED_DATE,
            "provenance_class": "community-hosted",
            "provenance_note": FEDRAMP_PROVENANCE_NOTE,
            "controls": ids,
        }
    write_json(DATA / "catalog" / "fedramp-rev5-baselines.json", {"baselines": fed})


def build_version_diff() -> None:
    """Parse official NIST SP 800-53 Rev 4 -> Rev 5 comparison workbook into canonical JSON."""
    wb = openpyxl.load_workbook(SOURCES / "sp800-53r4-to-r5-comparison-workbook.xlsx", read_only=True)
    ws = wb["Rev4 Rev5 Compared"]
    entries = []
    for i, row in enumerate(ws.iter_rows(values_only=True)):
        if i < 2:
            continue
        cid = row[0]
        if not cid or not isinstance(cid, str):
            continue
        cid_clean = cid.strip()
        if not re.match(r"^[A-Z]{2}-\d+", cid_clean):
            continue
        title = " ".join(str(row[1] or "").split())
        baselines = []
        if row[2] and str(row[2]).strip().upper() == "X":
            baselines.append("privacy")
        if row[3] and str(row[3]).strip().upper() == "X":
            baselines.append("low")
        if row[4] and str(row[4]).strip().upper() == "X":
            baselines.append("moderate")
        if row[5] and str(row[5]).strip().upper() == "X":
            baselines.append("high")
        substantive = str(row[6] or "").strip().upper() == "Y"
        changed_elements = " | ".join(line.strip() for line in str(row[7] or "").splitlines() if line.strip())
        change_details = " ".join(str(row[8] or "").split())

        ce_lower = changed_elements.lower()
        if "new base control" in ce_lower or "new control enhancement" in ce_lower:
            change_type = "new"
        elif "withdrawn" in ce_lower:
            change_type = "withdrawn"
        elif substantive:
            change_type = "modified"
        elif changed_elements and changed_elements.strip().upper() != "N":
            change_type = "editorial"
        else:
            # NIST legend: an "N" in the Changed Elements column marks a control unchanged from Rev 4
            # (including controls previously withdrawn in Rev 4).
            change_type = "unchanged"

        entries.append(
            {
                "control_id": cid_clean,
                "oscal_id": normalize_sp800_53_id(cid_clean),
                "title": title,
                "change_type": change_type,
                "substantive_change": substantive,
                "changed_elements": changed_elements,
                "change_details": change_details,
                "baselines_rev5": baselines,
            }
        )

    write_json(
        DATA / "catalog" / "sp800-53-r4-to-r5-diff.json",
        {
            "metadata": {
                "source_document": "NIST SP 800-53 Rev 4 to Rev 5 Comparison Workbook",
                "source_url": "https://csrc.nist.gov/files/pubs/sp/800/53/r5/upd1/final/docs/sp800-53r4-to-r5-comparison-workbook.xlsx",
                "retrieved_date": RETRIEVED_DATE,
                "provenance_class": "official",
                "license": "Public Domain (U.S. Government / NIST)",
            },
            "entries": entries,
        },
    )


def build_official_mappings(controls_by_id: dict[str, dict[str, Any]], family_ids: set[str]) -> None:
    """Build all 4 official NIST primary-source mapping datasets."""
    # 1. NIST CSF 2.0 -> SP 800-53 Rev 5 (Official NIST CPRT JSON)
    with (SOURCES / "cprt_csf_2_0_0.json").open("r", encoding="utf-8") as f:
        csf_cprt = json.load(f)["response"]["elements"]
    csf_titles = {
        e["element_identifier"]: " ".join(str(e.get("text") or e.get("title") or "").split())
        for e in csf_cprt["elements"]
    }
    csf2_maps = []
    seen = set()
    for r in csf_cprt["relationships"]:
        if r.get("dest_doc_identifier") != "SP_800_53_5_1_1":
            continue
        src_id = r["source_element_identifier"].strip()
        tgt_raw = r["dest_element_identifier"].strip()
        tgt = normalize_sp800_53_id(tgt_raw)
        gran = "control-family" if tgt in family_ids else "control"
        if gran == "control" and tgt not in controls_by_id:
            continue
        key = (src_id, tgt)
        if key in seen:
            continue
        seen.add(key)
        csf2_maps.append(
            {
                "mapping_id": f"csf2-{len(csf2_maps) + 1:04d}",
                "source_control_id": src_id,
                "source_control_title": csf_titles.get(src_id, src_id),
                "target_sp800_53_id": tgt,
                "target_granularity": gran,
                "relationship": "intersects-with",
                "confidence": "high",
                "rationale": f"Official NIST CPRT CSF 2.0 informative reference linking {src_id} to SP 800-53 {tgt_raw}.",
            }
        )
    write_json(
        DATA / "mappings" / "official" / "csf-2.0-to-sp800-53r5.json",
        {
            "framework": {
                "id": "csf-2.0",
                "name": "NIST Cybersecurity Framework (CSF)",
                "version": "2.0",
                "catalog_href": "https://raw.githubusercontent.com/usnistgov/oscal-content/main/nist.gov/CSF/v2.0/json/NIST_CSF_v2.0_catalog.json",
            },
            "provenance": {
                "source_document": "NIST CPRT Cybersecurity Framework 2.0 Export (CSF_2_0_0)",
                "source_version": "2.0.0",
                "source_url": "https://csrc.nist.gov/extensions/nudp/services/json/nudp/framework/version/csf_2_0_0/export/json?element=all",
                "retrieved_date": RETRIEVED_DATE,
                "provenance_class": "official",
                "authority": "National Institute of Standards and Technology (NIST)",
                "license": "Public Domain (U.S. Government / NIST)",
                "method": "human",
                "matching_rationale": "functional",
            },
            "mappings": csf2_maps,
        },
    )

    # 2. NIST SP 800-171 Rev 3 -> SP 800-53 Rev 5 (Official NIST CPRT JSON)
    with (SOURCES / "cprt_sp_800_171_3_0_0.json").open("r", encoding="utf-8") as f:
        s171_cprt = json.load(f)["response"]["elements"]
    s171_titles = {
        e["element_identifier"]: " ".join(str(e.get("title") or e.get("text") or "").split())[:200]
        for e in s171_cprt["elements"]
    }
    s171_maps = []
    seen = set()
    for r in s171_cprt["relationships"]:
        if r.get("dest_doc_identifier") != "SP_800_53_5_1_1":
            continue
        src_id = r["source_element_identifier"].strip()
        tgt_raw = r["dest_element_identifier"].strip()
        tgt = normalize_sp800_53_id(tgt_raw)
        if tgt not in controls_by_id:
            continue
        key = (src_id, tgt)
        if key in seen:
            continue
        seen.add(key)
        s171_maps.append(
            {
                "mapping_id": f"sp800171r3-{len(s171_maps) + 1:04d}",
                "source_control_id": src_id,
                "source_control_title": s171_titles.get(src_id, src_id),
                "target_sp800_53_id": tgt,
                "target_granularity": "control",
                "relationship": "subset-of",
                "confidence": "high",
                "rationale": f"Official NIST CPRT SP 800-171 Rev 3 CUI requirement {src_id} derived from SP 800-53 {tgt_raw}.",
            }
        )
    write_json(
        DATA / "mappings" / "official" / "sp800-171r3-to-sp800-53r5.json",
        {
            "framework": {
                "id": "sp800-171r3",
                "name": "NIST SP 800-171 Rev 3 (Protecting CUI)",
                "version": "3.0.0",
                "catalog_href": "https://raw.githubusercontent.com/usnistgov/oscal-content/main/nist.gov/SP800-171/rev3/json/NIST_SP800-171_rev3_catalog.json",
            },
            "provenance": {
                "source_document": "NIST CPRT SP 800-171 Rev 3 Export (SP_800_171_3_0_0)",
                "source_version": "3.0.0",
                "source_url": "https://csrc.nist.gov/extensions/nudp/services/json/nudp/framework/version/sp_800_171_3_0_0/export/json?element=all",
                "retrieved_date": RETRIEVED_DATE,
                "provenance_class": "official",
                "authority": "National Institute of Standards and Technology (NIST)",
                "license": "Public Domain (U.S. Government / NIST)",
                "method": "human",
                "matching_rationale": "functional",
            },
            "mappings": s171_maps,
        },
    )

    # 3 & 4. Official NIST CSF 1.1 & Privacy Framework 1.0 -> SP 800-53 Rev 5 workbook
    wb = openpyxl.load_workbook(SOURCES / "csf-pf-to-sp800-53r5-mappings.xlsx", read_only=True)

    def _parse_control_list(cell_val: Any) -> list[str]:
        if not cell_val:
            return []
        text = str(cell_val)
        # Match SP 800-53 controls like AC-2, AC-2(1), SI-12(1), PM-5
        tokens = re.findall(r"[A-Z]{2}-\d+(?:\(\d+\))?", text)
        out = []
        for tok in tokens:
            norm = normalize_sp800_53_id(tok)
            if norm in controls_by_id and norm not in out:
                out.append(norm)
        return out

    # CSF 1.1 sheet
    ws_csf11 = wb["CSF to SP 800-53r5"]
    csf11_maps = []
    seen = set()
    for i, row in enumerate(ws_csf11.iter_rows(values_only=True)):
        if i < 2:
            continue
        sub_raw = str(row[2] or "").strip()
        m = re.match(r"^([A-Z]{2}\.[A-Z]{2}-\d+):\s*(.+)$", sub_raw)
        if not m:
            continue
        src_id, src_title = m.group(1), " ".join(m.group(2).split())
        for tgt in _parse_control_list(row[3]):
            key = (src_id, tgt)
            if key in seen:
                continue
            seen.add(key)
            csf11_maps.append(
                {
                    "mapping_id": f"csf11-{len(csf11_maps) + 1:04d}",
                    "source_control_id": src_id,
                    "source_control_title": src_title,
                    "target_sp800_53_id": tgt,
                    "target_granularity": "control",
                    "relationship": "intersects-with",
                    "confidence": "high",
                    "rationale": f"Official NIST CSF 1.1 to SP 800-53 Rev 5 workbook mapping ({src_id} -> {format_display_sp800_53_id(tgt)}).",
                }
            )
    write_json(
        DATA / "mappings" / "official" / "csf-1.1-to-sp800-53r5.json",
        {
            "framework": {
                "id": "csf-1.1",
                "name": "NIST Cybersecurity Framework (CSF)",
                "version": "1.1",
                "catalog_href": "https://csrc.nist.gov/files/pubs/sp/800/53/r5/upd1/final/docs/csf-pf-to-sp800-53r5-mappings.xlsx",
            },
            "provenance": {
                "source_document": "NIST CSF 1.1 and Privacy Framework 1.0 to SP 800-53 Rev 5 Mappings Workbook",
                "source_version": "Rev 5 Update 1",
                "source_url": "https://csrc.nist.gov/files/pubs/sp/800/53/r5/upd1/final/docs/csf-pf-to-sp800-53r5-mappings.xlsx",
                "retrieved_date": RETRIEVED_DATE,
                "provenance_class": "official",
                "authority": "National Institute of Standards and Technology (NIST)",
                "license": "Public Domain (U.S. Government / NIST)",
                "method": "human",
                "matching_rationale": "functional",
            },
            "mappings": csf11_maps,
        },
    )

    # Privacy Framework 1.0 sheet
    ws_pf = wb["PF to SP 800-53r5"]
    pf_maps = []
    seen = set()
    for i, row in enumerate(ws_pf.iter_rows(values_only=True)):
        if i < 3:
            continue
        sub_raw = str(row[3] or "").strip()
        m = re.match(r"^([A-Z]{2}\.[A-Z]{2}-P\d+):\s*(.+)$", sub_raw)
        if not m:
            continue
        src_id, src_title = m.group(1), " ".join(m.group(2).split())
        for tgt in _parse_control_list(row[4]):
            key = (src_id, tgt)
            if key in seen:
                continue
            seen.add(key)
            pf_maps.append(
                {
                    "mapping_id": f"pf10-{len(pf_maps) + 1:04d}",
                    "source_control_id": src_id,
                    "source_control_title": src_title,
                    "target_sp800_53_id": tgt,
                    "target_granularity": "control",
                    "relationship": "intersects-with",
                    "confidence": "high",
                    "rationale": f"Official NIST Privacy Framework 1.0 to SP 800-53 Rev 5 workbook mapping ({src_id} -> {format_display_sp800_53_id(tgt)}).",
                }
            )
    write_json(
        DATA / "mappings" / "official" / "privacy-1.0-to-sp800-53r5.json",
        {
            "framework": {
                "id": "privacy-1.0",
                "name": "NIST Privacy Framework",
                "version": "1.0",
                "catalog_href": "https://csrc.nist.gov/extensions/nudp/services/json/nudp/framework/version/pf_1_0_0/export/json?element=all",
            },
            "provenance": {
                "source_document": "NIST CSF 1.1 and Privacy Framework 1.0 to SP 800-53 Rev 5 Mappings Workbook",
                "source_version": "1.0 / SP 800-53 Rev 5",
                "source_url": "https://csrc.nist.gov/files/pubs/sp/800/53/r5/upd1/final/docs/csf-pf-to-sp800-53r5-mappings.xlsx",
                "retrieved_date": RETRIEVED_DATE,
                "provenance_class": "official",
                "authority": "National Institute of Standards and Technology (NIST)",
                "license": "Public Domain (U.S. Government / NIST)",
                "method": "human",
                "matching_rationale": "functional",
            },
            "mappings": pf_maps,
        },
    )


def build_curated_mappings(controls_by_id: dict[str, dict[str, Any]]) -> None:
    """Build author-curated mappings (ISO 27001:2022, ISO 42001:2023, NIST AI RMF 1.0)."""

    def _expand_curated(
        prefix: str,
        defs: list[tuple[str, str, list[tuple[str, str, str, str]]]],
    ) -> list[dict[str, Any]]:
        out = []
        seen = set()
        for src_id, src_title, targets in defs:
            for tgt_raw, rel, conf, rat in targets:
                tgt = normalize_sp800_53_id(tgt_raw)
                assert tgt in controls_by_id, f"Invalid SP 800-53 target {tgt} in {prefix} {src_id}"
                assert controls_by_id[tgt]["status"] != "withdrawn", f"Withdrawn SP 800-53 target {tgt} in {prefix} {src_id}"
                key = (src_id, tgt)
                if key in seen:
                    continue
                seen.add(key)
                out.append(
                    {
                        "mapping_id": f"{prefix}-{len(out) + 1:04d}",
                        "source_control_id": src_id,
                        "source_control_title": src_title,
                        "target_sp800_53_id": tgt,
                        "target_granularity": "control",
                        "relationship": rel,
                        "confidence": conf,
                        "rationale": rat,
                    }
                )
        return out

    # 1. ISO/IEC 27001:2022
    write_json(
        DATA / "mappings" / "curated" / "iso27001-2022-to-sp800-53r5.json",
        {
            "framework": {
                "id": "iso27001-2022",
                "name": "ISO/IEC 27001:2022 Annex A",
                "version": "2022",
                "catalog_href": "https://www.iso.org/standard/27001",
            },
            "provenance": {
                "source_document": "Author-Curated ISO/IEC 27001:2022 Annex A to NIST SP 800-53 Rev 5.2.0 Crosswalk (control IDs + original paraphrases only; no ISO text)",
                "source_version": "1.0.0",
                "source_url": "https://github.com/salilkyadav/nist-800-53-mapping-hub",
                "retrieved_date": RETRIEVED_DATE,
                "provenance_class": "curated",
                "authority": "Salil Kumar Yadav (Community/Author-Curated)",
                "license": "CC BY 4.0",
                "method": "human",
                "matching_rationale": "functional",
            },
            "mappings": _expand_curated("iso27001", ISO_27001_2022_MAPPINGS),
        },
    )

    # 2. ISO/IEC 42001:2023
    write_json(
        DATA / "mappings" / "curated" / "iso42001-2023-to-sp800-53r5.json",
        {
            "framework": {
                "id": "iso42001-2023",
                "name": "ISO/IEC 42001:2023 Annex A (AI Management System)",
                "version": "2023",
                "catalog_href": "https://www.iso.org/standard/81230.html",
            },
            "provenance": {
                "source_document": "Author-Curated ISO/IEC 42001:2023 Annex A to NIST SP 800-53 Rev 5.2.0 Crosswalk (control IDs + original paraphrases only; no ISO text)",
                "source_version": "1.0.0",
                "source_url": "https://github.com/salilkyadav/nist-800-53-mapping-hub",
                "retrieved_date": RETRIEVED_DATE,
                "provenance_class": "curated",
                "authority": "Salil Kumar Yadav (Community/Author-Curated)",
                "license": "CC BY 4.0",
                "method": "human",
                "matching_rationale": "functional",
            },
            "mappings": _expand_curated("iso42001", ISO_42001_2023_MAPPINGS),
        },
    )

    # 3. NIST AI RMF 1.0 (all 72 official leaf subcategories from NIST OSCAL catalog)
    with (SOURCES / "oscal_ai_rmf_v1_catalog.json").open("r", encoding="utf-8") as f:
        ai_cat = json.load(f)["catalog"]

    ai_defs: list[tuple[str, str, list[tuple[str, str, str, str]]]] = []
    for g in ai_cat.get("groups", []):
        for cat in g.get("controls", []):
            cat_id = cat["id"]
            targets = AI_RMF_1_0_CATEGORY_DEFAULTS[cat_id]
            for sub in cat.get("controls", []):
                sub_id = sub["id"]
                prose = ""
                for part in sub.get("parts", []):
                    # In the NIST AI RMF OSCAL catalog the subcategory outcome text is the "overview" part.
                    if part.get("name") == "overview" and part.get("prose"):
                        prose = " ".join(str(part["prose"]).split())
                        break
                title = f"{sub['title']}: {prose[:140]}" if prose else sub["title"]
                ai_defs.append((sub_id, title, AI_RMF_1_0_SUBCATEGORY_OVERRIDES.get(sub_id, targets)))

    write_json(
        DATA / "mappings" / "curated" / "ai-rmf-1.0-to-sp800-53r5.json",
        {
            "framework": {
                "id": "ai-rmf-1.0",
                "name": "NIST AI Risk Management Framework (AI RMF 1.0 / AI 100-1)",
                "version": "1.0",
                "catalog_href": "https://raw.githubusercontent.com/usnistgov/oscal-content/main/nist.gov/AI100-1/ver1/json/NIST_AI-RMF_v1_catalog.json",
            },
            "provenance": {
                "source_document": "Author-Curated NIST AI RMF 1.0 (using official NIST OSCAL catalog IDs) to NIST SP 800-53 Rev 5.2.0 Crosswalk",
                "source_version": "1.0.0",
                "source_url": "https://raw.githubusercontent.com/usnistgov/oscal-content/main/nist.gov/AI100-1/ver1/json/NIST_AI-RMF_v1_catalog-min.json",
                "retrieved_date": RETRIEVED_DATE,
                "provenance_class": "curated",
                "authority": "Salil Kumar Yadav (Curated over NIST Public-Domain Catalog)",
                "license": "CC BY 4.0 (NIST AI RMF catalog text is Public Domain)",
                "method": "human",
                "matching_rationale": "functional",
            },
            "mappings": _expand_curated("airmf", ai_defs),
        },
    )


def build_static_explorer(hub: MappingHub) -> None:
    """Generate a zero-dependency static HTML explorer in docs/index.html for GitHub Pages."""
    compact_rows = [
        {
            "fw": r.framework_id,
            "src": r.source_control_id,
            "st": r.source_control_title[:110],
            "tgt": format_display_sp800_53_id(r.target_sp800_53_id),
            "g": r.target_granularity,
            "rel": r.relationship,
            "p": r.provenance_class,
            "c": r.confidence,
            "rat": r.rationale[:160],
        }
        for r in hub.records
    ]
    summary = hub.summary()
    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>NIST SP 800-53 Rev 5.2.0 Mapping Hub — Explorer</title>
  <style>
    :root {{ --bg:#0f172a; --card:#1e293b; --text:#e2e8f0; --muted:#94a3b8; --accent:#38bdf8; --ok:#22c55e; --warn:#f59e0b; }}
    * {{ box-sizing: border-box; }}
    body {{ margin:0; font-family: system-ui, -apple-system, sans-serif; background:var(--bg); color:var(--text); line-height:1.5; }}
    header {{ padding:1.5rem 2rem; border-bottom:1px solid #334155; background:#0b1220; }}
    h1 {{ margin:0 0 .25rem; font-size:1.5rem; color:#fff; }}
    .sub {{ color:var(--muted); font-size:.95rem; }}
    main {{ max-width:1280px; margin:0 auto; padding:1.5rem 2rem; }}
    .stats {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(170px,1fr)); gap:1rem; margin-bottom:1.25rem; }}
    .stat {{ background:var(--card); padding:1rem; border-radius:.6rem; border:1px solid #334155; }}
    .stat .val {{ font-size:1.4rem; font-weight:700; color:var(--accent); }}
    .stat .lbl {{ font-size:.82rem; color:var(--muted); }}
    .controls {{ display:flex; flex-wrap:wrap; gap:.75rem; margin-bottom:1rem; }}
    input, select {{ background:var(--card); color:var(--text); border:1px solid #475569; border-radius:.4rem; padding:.55rem .75rem; font-size:.92rem; }}
    input {{ flex:1; min-width:240px; }}
    table {{ width:100%; border-collapse:collapse; background:var(--card); border-radius:.6rem; overflow:hidden; font-size:.88rem; }}
    th, td {{ padding:.6rem .75rem; border-bottom:1px solid #334155; text-align:left; vertical-align:top; }}
    th {{ background:#162033; color:#cbd5e1; position:sticky; top:0; }}
    .badge {{ display:inline-block; padding:.15rem .45rem; border-radius:.3rem; font-size:.75rem; font-weight:600; }}
    .official {{ background:#14532d; color:#86efac; }}
    .curated {{ background:#78350f; color:#fde68a; }}
    code {{ color:#7dd3fc; font-size:.85rem; }}
    footer {{ margin-top:2rem; color:var(--muted); font-size:.82rem; text-align:center; }}
  </style>
</head>
<body>
  <header>
    <h1>NIST SP 800-53 Rev {summary['catalog_version']} Mapping Hub</h1>
    <div class="sub">Institution-grade, OSCAL v1.2.3-native control crosswalks with explicit official vs. curated provenance.</div>
  </header>
  <main>
    <div class="stats">
      <div class="stat"><div class="val">{summary['controls_total']}</div><div class="lbl">SP 800-53 Rev 5.2.0 Controls ({summary['controls_active']} active)</div></div>
      <div class="stat"><div class="val">{summary['total_mappings']}</div><div class="lbl">Total Traceable Mappings</div></div>
      <div class="stat"><div class="val">{summary['official_mappings']}</div><div class="lbl">Official NIST Mappings</div></div>
      <div class="stat"><div class="val">{summary['curated_mappings']}</div><div class="lbl">Author-Curated Mappings</div></div>
      <div class="stat"><div class="val">{len(summary['baselines'])}</div><div class="lbl">SP 800-53B &amp; FedRAMP Baselines</div></div>
    </div>
    <div class="controls">
      <input id="q" type="search" placeholder="Filter by SP 800-53 ID (e.g. AC-2), external ID (e.g. A.5.18, DE.CM-03), or keyword..." />
      <select id="fw">
        <option value="">All Frameworks</option>
        {"".join(f'<option value="{k}">{k} ({v["provenance_class"]})</option>' for k, v in summary["frameworks"].items())}
      </select>
      <select id="prov">
        <option value="">Official + Curated</option>
        <option value="official">Official Only</option>
        <option value="curated">Curated Only</option>
      </select>
    </div>
    <div id="count" class="sub" style="margin-bottom:.5rem;"></div>
    <table>
      <thead>
        <tr>
          <th>Framework</th>
          <th>Source Control</th>
          <th>SP 800-53 Rev 5</th>
          <th>Relationship</th>
          <th>Provenance</th>
          <th>Rationale</th>
        </tr>
      </thead>
      <tbody id="rows"></tbody>
    </table>
    <footer>
      Maintained by Salil Kumar Yadav &middot; Code: Apache-2.0 &middot; Curated Data: CC BY 4.0 &middot; NIST Data: U.S. Government Public Domain
    </footer>
  </main>
  <script>
    const DATA = {json.dumps(compact_rows, separators=(",", ":"))};
    const qEl = document.getElementById("q");
    const fwEl = document.getElementById("fw");
    const provEl = document.getElementById("prov");
    const tbody = document.getElementById("rows");
    const countEl = document.getElementById("count");
    function esc(s) {{ return String(s).replace(/[&<>"]/g, c => ({{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}}[c])); }}
    function render() {{
      const q = qEl.value.trim().toLowerCase();
      const fw = fwEl.value;
      const prov = provEl.value;
      const filtered = DATA.filter(r => {{
        if (fw && r.fw !== fw) return false;
        if (prov && r.p !== prov) return false;
        if (q) {{
          const hay = (r.fw + " " + r.src + " " + r.st + " " + r.tgt + " " + r.rat).toLowerCase();
          if (!hay.includes(q)) return false;
        }}
        return true;
      }});
      countEl.textContent = "Showing " + Math.min(filtered.length, 250) + " of " + filtered.length + " matching mappings";
      tbody.innerHTML = filtered.slice(0, 250).map(r =>
        "<tr>" +
        "<td><code>" + esc(r.fw) + "</code></td>" +
        "<td><code>" + esc(r.src) + "</code><br/><span style='color:#94a3b8;font-size:.8rem'>" + esc(r.st) + "</span></td>" +
        "<td><code>" + esc(r.tgt) + "</code><br/><span style='color:#94a3b8;font-size:.75rem'>" + esc(r.g) + "</span></td>" +
        "<td><code>" + esc(r.rel) + "</code></td>" +
        "<td><span class='badge " + esc(r.p) + "'>" + esc(r.p) + "</span></td>" +
        "<td>" + esc(r.rat) + "</td>" +
        "</tr>"
      ).join("");
    }}
    qEl.addEventListener("input", render);
    fwEl.addEventListener("change", render);
    provEl.addEventListener("change", render);
    render();
  </script>
</body>
</html>
"""
    out = ROOT / "docs" / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html, encoding="utf-8")


def main() -> None:
    print("[1/6] Building SP 800-53 Rev 5.2.0 & Rev 4 catalog indexes...")
    controls_by_id, family_ids = build_catalog_indexes()
    print(f"      Indexed {len(controls_by_id)} Rev 5.2.0 controls across {len(family_ids)} families.")

    print("[2/6] Building SP 800-53B and FedRAMP Rev 5 baselines...")
    build_baselines()

    print("[3/6] Building official NIST SP 800-53 Rev 4 -> Rev 5 diff dataset...")
    build_version_diff()

    print("[4/6] Building official NIST and author-curated mapping datasets...")
    build_official_mappings(controls_by_id, family_ids)
    build_curated_mappings(controls_by_id)

    print("[5/6] Exporting OSCAL v1.2.3, CSV, XLSX, Markdown, and static HTML explorer...")
    hub = MappingHub(repo_root=ROOT)
    out_dir = DATA / "exports"
    export_oscal(hub.records, hub.frameworks, out_dir / "oscal")
    export_csv(hub.records, out_dir / "csv")
    export_xlsx(hub.records, hub.frameworks, out_dir / "xlsx" / "nist-800-53-mapping-hub.xlsx")
    export_markdown(hub.records, hub.frameworks, out_dir / "markdown")
    build_static_explorer(hub)

    print("[6/6] Running strict data-integrity & OSCAL v1.2.3 JSON Schema validation...")
    report = run_integrity_checks(hub, validate_oscal_exports=True)
    summary = hub.summary()
    print(json.dumps(summary, indent=2))
    print(
        f"Validation: ok={report.ok}, mappings={report.checked_mappings}, "
        f"baselines={report.checked_baselines}, oscal_files={report.checked_oscal_files}, "
        f"errors={len(report.errors)}, warnings={len(report.warnings)}"
    )
    if report.warnings:
        print("Warnings (first 10):")
        for w in report.warnings[:10]:
            print("  WARN:", w)
    if report.errors:
        print("ERRORS:")
        for e in report.errors[:25]:
            print("  ERR:", e)
        sys.exit(1)


if __name__ == "__main__":
    main()
