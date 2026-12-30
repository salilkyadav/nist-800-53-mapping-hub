# Changelog

All notable changes to this project (both tooling code and mapping data) are documented here.
This project follows [Semantic Versioning 2.0.0](https://semver.org/) as detailed in
`docs/VERSIONING_POLICY.md`.

## [Unreleased]

### Fixed
- **Curated relationships:** ISO/IEC 27001 and ISO/IEC 42001 mappings that marked one control `equivalent-to` several distinct controls were changed to `intersects-with` (42 mappings). Inverted `subset-of` relationships were corrected: A.5.2 -> PM-2, A.7.5 -> PE-13/PE-15 and A.7.11 -> PE-9/PE-11/PE-14 are now `superset-of`; A.5.5 -> IR-6 and A.7.10 -> MP-2 are now `intersects-with`.
- **AI RMF subcategories:** GOVERN 1.6, GOVERN 1.7, GOVERN 2.2, GOVERN 6.2, MANAGE 2.4, MEASURE 2.10 and MEASURE 3.3 now have subcategory-specific targets instead of category defaults.
- **Packaging:** Wheels and source distributions now bundle `data/` and `schemas/`; previously an installed `nist-map` failed with `FileNotFoundError`.
- **CLI:** Unknown baselines, frameworks, and missing data directories now produce clean error messages. `lookup` exits with status 1 when nothing matches, and reverse prefix lookup now requires a trailing `*`.

### Added
- Integrity checks that the CSV export matches the canonical mappings, that OSCAL exports satisfy the oscal-cli 3.2.0 constraints checked here (namespaced custom properties, no one-item `mappings` array) and reference known source ids, and that curated `equivalent-to` mappings are one-to-one.
- `docs/source-checksums.sha256` and checksum verification in `scripts/fetch_sources.sh`.
- Deterministic XLSX export (fixed archive timestamps and document dates).

### Removed
- Unused `pyyaml` dependency.
- **OSCAL exports:** All 7 `mapping-collection` files now pass NIST oscal-cli 3.2.0. Custom properties carry a namespace, and the single `mapping` is emitted as an object because oscal-cli rejects a one-item `mappings` array. SP 800-171 Rev 3 source `id-ref` values now use the NIST OSCAL catalog ids (`SP_800_171_03.01.01`).
- **Transitive relationships:** The second hop is now inverted before composition, so `A equivalent-to H` with `B subset-of H` yields `A superset-of B` instead of `subset-of`.
- **Rev 4 -> Rev 5 diff:** Entries whose Changed Elements column is `N` are now `unchanged` (221 entries) instead of `editorial`, matching the NIST workbook legend.
- **FedRAMP provenance:** FedRAMP Rev 5 baselines are labelled `community-hosted` because `OSCAL-Foundation/fedramp-resources` is a community repository, not a FedRAMP/GSA publication. Documentation now names the legacy FedRAMP Rev 5 baseline workbook and the FedRAMP Consolidated Rules for 2026.
- **ISO/IEC 42001 A.9.3 and A.9.4:** Corrected the paraphrases and mappings to match the sister repository `iso27001-42001-crosswalk`.
- **AI RMF titles:** Subcategory outcome text is now read from the OSCAL `overview` part, so titles are no longer just the subcategory id.
- **README:** Replaced the sample lookup output with the actual CLI output and removed stale `docs/ci/` references to the CI workflow.

## [1.0.0] - 2026-12-30

### Added
- **Authoritative Catalog & Baselines:**
  - Indexed NIST SP 800-53 Rev 5 Release 5.2.0 (20 families, 1,196 controls: 1,014 active, 182 withdrawn) from `usnistgov/oscal-content`.
  - Indexed NIST SP 800-53B Rev 5 baselines (Low: 149, Moderate: 287, High: 370, Privacy: 96).
  - Indexed FedRAMP Rev 5 OSCAL baselines via the community repository `OSCAL-Foundation/fedramp-resources` (Low: 156, Moderate: 323, High: 410, LI-SaaS: 156).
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
