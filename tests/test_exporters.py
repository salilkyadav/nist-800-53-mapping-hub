"""Round-trip tests for OSCAL v1.2.3, CSV, XLSX, and Markdown exporters."""

from __future__ import annotations

import csv
import json
from pathlib import Path

import openpyxl

from nist_mapping_hub.engine import MappingHub
from nist_mapping_hub.exporters import export_csv, export_markdown, export_oscal, export_xlsx
from nist_mapping_hub.oscal import validate_oscal_mapping_document


def test_all_exporters_round_trip(tmp_path: Path) -> None:
    hub = MappingHub()

    oscal_files = export_oscal(hub.records, hub.frameworks, tmp_path / "oscal")
    assert len(oscal_files) == len(hub.frameworks)
    # Validate one generated OSCAL file against official schema
    sample_doc = json.loads(oscal_files[0].read_text(encoding="utf-8"))
    assert validate_oscal_mapping_document(sample_doc, hub.schema_path) == []

    csv_files = export_csv(hub.records, tmp_path / "csv")
    assert (tmp_path / "csv" / "all-mappings.csv").exists()
    with (tmp_path / "csv" / "all-mappings.csv").open("r", encoding="utf-8") as f:
        rows = list(csv.reader(f))
    assert len(rows) == len(hub.records) + 1

    xlsx_path = export_xlsx(hub.records, hub.frameworks, tmp_path / "xlsx" / "hub.xlsx")
    wb = openpyxl.load_workbook(xlsx_path, read_only=True)
    assert "Summary" in wb.sheetnames
    assert len(wb.sheetnames) == len(hub.frameworks) + 1

    md_files = export_markdown(hub.records, hub.frameworks, tmp_path / "markdown")
    assert len(md_files) == len(hub.frameworks)
    assert "Provenance Class" in md_files[0].read_text(encoding="utf-8")
