"""Exporters for OSCAL v1.2.3 JSON, CSV, XLSX, and Markdown crosswalk formats."""

from __future__ import annotations

import csv
import datetime
import io
import json
import re
import zipfile
from collections import defaultdict
from pathlib import Path
from typing import Any

import openpyxl
from openpyxl.styles import Font, PatternFill

from .loader import format_display_sp800_53_id
from .models import MappingRecord, Provenance
from .oscal import build_oscal_mapping_collection

CSV_COLUMNS = [
    "mapping_id",
    "framework_id",
    "framework_name",
    "framework_version",
    "source_control_id",
    "source_control_title",
    "target_sp800_53_id",
    "target_sp800_53_display",
    "target_granularity",
    "relationship",
    "provenance_class",
    "confidence",
    "source_document",
    "source_version",
    "source_url",
    "retrieved_date",
    "rationale",
]


def _record_row(rec: MappingRecord) -> list[str]:
    return [
        rec.mapping_id,
        rec.framework_id,
        rec.framework_name,
        rec.framework_version,
        rec.source_control_id,
        rec.source_control_title,
        rec.target_sp800_53_id,
        format_display_sp800_53_id(rec.target_sp800_53_id),
        rec.target_granularity,
        rec.relationship,
        rec.provenance_class,
        rec.confidence,
        rec.source_document,
        rec.source_version,
        rec.source_url,
        rec.retrieved_date,
        rec.rationale,
    ]


def export_csv(records: list[MappingRecord], out_dir: Path) -> list[Path]:
    """Write combined and per-framework CSV files."""
    out_dir.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []

    all_path = out_dir / "all-mappings.csv"
    with all_path.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(CSV_COLUMNS)
        for rec in records:
            w.writerow(_record_row(rec))
    written.append(all_path)

    by_fw: dict[str, list[MappingRecord]] = defaultdict(list)
    for rec in records:
        by_fw[rec.framework_id].append(rec)

    for fw_id, fw_recs in sorted(by_fw.items()):
        p = out_dir / f"{fw_id}-to-sp800-53r5.csv"
        with p.open("w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(CSV_COLUMNS)
            for rec in fw_recs:
                w.writerow(_record_row(rec))
        written.append(p)

    return written


def export_xlsx(
    records: list[MappingRecord],
    frameworks: dict[str, dict[str, Any]],
    out_path: Path,
) -> Path:
    """Write a multi-sheet institutional Excel workbook with summary + per-framework tabs."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    wb = openpyxl.Workbook()
    header_font = Font(bold=True, color="FFFFFF")
    header_fill = PatternFill(start_color="1F4E78", end_color="1F4E78", fill_type="solid")

    ws_sum = wb.active
    ws_sum.title = "Summary"
    sum_headers = [
        "Framework ID",
        "Framework Name",
        "Version",
        "Provenance Class",
        "Mapping Count",
        "Source Document",
        "Source Version",
        "Retrieved Date",
        "License",
    ]
    ws_sum.append(sum_headers)
    for cell in ws_sum[1]:
        cell.font = header_font
        cell.fill = header_fill

    by_fw: dict[str, list[MappingRecord]] = defaultdict(list)
    for rec in records:
        by_fw[rec.framework_id].append(rec)

    for fw_id, meta in sorted(frameworks.items()):
        fw = meta["framework"]
        prov: Provenance = meta["provenance"]
        ws_sum.append(
            [
                fw_id,
                fw["name"],
                fw["version"],
                prov.provenance_class,
                len(by_fw[fw_id]),
                prov.source_document,
                prov.source_version,
                prov.retrieved_date,
                prov.license,
            ]
        )

    for fw_id, fw_recs in sorted(by_fw.items()):
        sheet_name = fw_id[:31]
        ws = wb.create_sheet(title=sheet_name)
        ws.append(CSV_COLUMNS)
        for cell in ws[1]:
            cell.font = header_font
            cell.fill = header_fill
        for rec in fw_recs:
            ws.append(_record_row(rec))

    wb.properties.created = FIXED_XLSX_TIMESTAMP
    wb.properties.modified = FIXED_XLSX_TIMESTAMP
    wb.save(out_path)
    normalize_xlsx_archive(out_path)
    return out_path


# Fixed timestamp so rebuilding the workbook from identical data yields identical bytes.
FIXED_XLSX_TIMESTAMP = datetime.datetime(2026, 12, 30, 0, 0, 0)
_FIXED_ZIP_DATE = (2026, 12, 30, 0, 0, 0)


def normalize_xlsx_archive(path: Path) -> None:
    """Rewrite an .xlsx archive with sorted entries and fixed timestamps for reproducibility."""
    with zipfile.ZipFile(path, 'r') as src:
        entries = [(info, src.read(info.filename)) for info in src.infolist()]
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, 'w', compression=zipfile.ZIP_DEFLATED) as dst:
        for info, data in sorted(entries, key=lambda item: item[0].filename):
            if info.filename == 'docProps/core.xml':
                stamp = FIXED_XLSX_TIMESTAMP.strftime('%Y-%m-%dT%H:%M:%SZ').encode()
                data = re.sub(rb'(<dcterms:(?:created|modified)[^>]*>)[^<]*(</dcterms:(?:created|modified)>)',
                              lambda m: m.group(1) + stamp + m.group(2), data)
            zi = zipfile.ZipInfo(info.filename, date_time=_FIXED_ZIP_DATE)
            zi.compress_type = zipfile.ZIP_DEFLATED
            zi.external_attr = info.external_attr
            zi.create_system = 3
            dst.writestr(zi, data)
    path.write_bytes(buf.getvalue())


def export_markdown(
    records: list[MappingRecord],
    frameworks: dict[str, dict[str, Any]],
    out_dir: Path,
) -> list[Path]:
    """Write human-readable Markdown crosswalk tables with full provenance headers."""
    out_dir.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []
    by_fw: dict[str, list[MappingRecord]] = defaultdict(list)
    for rec in records:
        by_fw[rec.framework_id].append(rec)

    for fw_id, fw_recs in sorted(by_fw.items()):
        meta = frameworks[fw_id]
        fw = meta["framework"]
        prov: Provenance = meta["provenance"]
        p = out_dir / f"{fw_id}-to-sp800-53r5.md"
        lines = [
            f"# {fw['name']} ({fw['version']}) to NIST SP 800-53 Rev 5.2.0 Crosswalk",
            "",
            f"- **Provenance Class:** `{prov.provenance_class}`",
            f"- **Source Document:** {prov.source_document} ({prov.source_version})",
            f"- **Authority:** {prov.authority}",
            f"- **Source URL:** {prov.source_url}",
            f"- **Retrieved Date:** {prov.retrieved_date}",
            f"- **Data License:** {prov.license}",
            f"- **Total Mappings:** {len(fw_recs)}",
            "",
            "| Source Control | Source Title / Paraphrase | SP 800-53 Rev 5 | Granularity | Relationship | Confidence | Rationale |",
            "| :--- | :--- | :--- | :--- | :--- | :--- | :--- |",
        ]
        for rec in fw_recs:
            title_esc = rec.source_control_title.replace("|", "\\|")
            rat_esc = rec.rationale.replace("|", "\\|")
            disp = format_display_sp800_53_id(rec.target_sp800_53_id)
            lines.append(
                f"| `{rec.source_control_id}` | {title_esc} | `{disp}` | {rec.target_granularity} | `{rec.relationship}` | {rec.confidence} | {rat_esc} |"
            )
        p.write_text("\n".join(lines) + "\n", encoding="utf-8")
        written.append(p)
    return written


def export_oscal(
    records: list[MappingRecord],
    frameworks: dict[str, dict[str, Any]],
    out_dir: Path,
) -> list[Path]:
    """Write OSCAL v1.2.3 mapping-collection JSON documents (one per framework)."""
    out_dir.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []
    by_fw: dict[str, list[MappingRecord]] = defaultdict(list)
    for rec in records:
        by_fw[rec.framework_id].append(rec)

    for fw_id, fw_recs in sorted(by_fw.items()):
        meta = frameworks[fw_id]
        doc = build_oscal_mapping_collection(
            framework_meta=meta["framework"],
            provenance=meta["provenance"],
            records=fw_recs,
        )
        p = out_dir / f"{fw_id}-to-sp800-53r5-oscal-mapping.json"
        p.write_text(json.dumps(doc, indent=2) + "\n", encoding="utf-8")
        written.append(p)
    return written
