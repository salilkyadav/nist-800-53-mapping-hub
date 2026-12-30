# Changelog

All notable changes to this project (both tooling code and mapping data) are documented here.
This project follows [Semantic Versioning 2.0.0](https://semver.org/) as detailed in
`docs/VERSIONING_POLICY.md`.

## [1.0.0] - 2026-12-30

### Added
- **Authoritative Catalog & Baselines:**
  - Indexed NIST SP 800-53 Rev 5 Release 5.2.0 (20 families, 1,196 controls: 1,014 active, 182 withdrawn) from `usnistgov/oscal-content`.
  - Indexed NIST SP 800-53B Rev 5 baselines (Low: 149, Moderate: 287, High: 370, Privacy: 96).
  - Indexed FedRAMP Rev 5 OSCAL baselines via `OSCAL-Foundation/fedramp-resources` (Low: 156, Moderate: 323, High: 410, LI-SaaS: 156).
  - Parsed official NIST SP 800-53 Rev 4 -> Rev 5 comparison workbook (1,189 entries).
- **Official NIST Mappings (`data/mappings/official/`, 1,527 mappings):**
  - NIST CSF 2.0 -> SP 800-53 Rev 5 (408 official CPRT family-level mappings).
  - NIST CSF 1.1 -> SP 800-53 Rev 5 (495 official NIST workbook control-level mappings).
  - NIST Privacy Framework 1.0 -> SP 800-53 Rev 5 (467 official NIST workbook control-level mappings).
  - NIST SP 800-171 Rev 3 -> SP 800-53 Rev 5 (157 official CPRT control-level mappings).
- **Curated Mappings (`data/mappings/curated/`, 373 mappings):**
  - ISO/IEC 27001:2022 Annex A -> SP 800-53 Rev 5 (164 mappings across all 93 controls; control IDs + original paraphrases only).
  - ISO/IEC 42001:2023 Annex A -> SP 800-53 Rev 5 (65 mappings across all 38 controls; control IDs + original paraphrases only).
  - NIST AI RMF 1.0 (AI 100-1) -> SP 800-53 Rev 5 (144 mappings across all 72 official subcategories).
- **OSCAL v1.2.3 & Multi-Format Exports:**
  - Generated and schema-validated 7 OSCAL v1.2.3 `mapping-collection` JSON files against the official NIST JSON Schema.
  - Exported CSV, multi-sheet XLSX, Markdown crosswalks, and static HTML explorer (`docs/index.html`).
- **Python CLI & Library (`nist-map`):**
  - Bidirectional lookup, derived transitive mapping, baseline gap/coverage analysis, Rev 4 -> Rev 5 diff, evidence-reuse matrix, and strict data-integrity validation.
