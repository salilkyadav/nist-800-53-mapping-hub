# NIST SP 800-53 Mapping Hub

**An institution-grade, OSCAL v1.2.3-native control-mapping hub centered on NIST SP 800-53 Rev 5 (Release 5.2.0).**

Built for enterprises, auditors, government bodies, and academic researchers who need **traceable, versioned, schema-validated control mappings** with strict separation between official primary-source NIST data and author-curated crosswalks.

---

## Why This Hub Exists

Most public compliance crosswalk spreadsheets mix official NIST mappings with unverified opinions, omit source versions, drift behind SP 800-53 updates, or copy copyrighted ISO text. This repository solves those problems with institutional rigor:

- **Authoritative sources first:** Built directly from NIST SP 800-53 Rev 5 **Release 5.2.0** (`usnistgov/oscal-content`), NIST CPRT JSON exports, NIST CSRC workbooks, and SP 800-53B baselines. The FedRAMP Rev 5 baseline control lists come from OSCAL profiles published by the OSCAL Foundation (`OSCAL-Foundation/fedramp-resources`), a community organization rather than FedRAMP itself; they match the legacy FedRAMP Rev 5 baseline workbook and are labelled `community-hosted`.
- **Audit-grade provenance on every mapping:** Every record carries `source_document`, `source_version`, `source_url`, `retrieved_date`, OLIR/OSCAL `relationship` (`equivalent-to`, `subset-of`, `superset-of`, `intersects-with`), `confidence`, and `rationale`.
- **Strict official vs. curated separation:** Official NIST mappings live in `data/mappings/official/`; author-curated crosswalks live in `data/mappings/curated/`; transitive two-hop mappings are computed at runtime and explicitly flagged `derived` with capped confidence.
- **OSCAL v1.2.3 native:** All 7 framework crosswalks are exported as OSCAL v1.2.3 `mapping-collection` JSON documents and validated against the official NIST `oscal_mapping_schema.json` and with NIST oscal-cli 3.2.0, alongside CSV, multi-sheet XLSX, Markdown, and a static HTML explorer (`docs/index.html`).
- **Copyright clean:** NIST and FedRAMP data are U.S. Government public domain. ISO/IEC 27001:2022 and ISO/IEC 42001:2023 mappings use **control IDs and original functional paraphrases only** — zero copyrighted ISO text.

---

## Supported Frameworks & Baselines

### Hub Catalog & Version Diff
- **NIST SP 800-53 Rev 5 (Release 5.2.0):** 20 families, 1,196 controls (1,014 active, 182 withdrawn) — Official NIST OSCAL Catalog
- **NIST SP 800-53 Rev 4 -> Rev 5 Diff:** 1,189 official control comparison entries — Official NIST Comparison Workbook (September 2020 Rev 5 vs Rev 4). Seven controls added in later Rev 5 releases (IA-13, IA-13(1), IA-13(2), IA-13(3), SA-15(13), SA-24, SI-2(7)) are not in this workbook.

### Control Crosswalks (1,900 Total Mappings)

| Framework ID | Framework | Version | Provenance | Granularity | Mappings | Primary Source |
| :--- | :--- | :--- | :--- | :--- | ---: | :--- |
| `csf-2.0` | NIST Cybersecurity Framework (CSF) | 2.0 | **Official** | Control Family | 408 | NIST CPRT `CSF_2_0_0` JSON |
| `csf-1.1` | NIST Cybersecurity Framework (CSF) | 1.1 | **Official** | Control | 495 | NIST CSRC `csf-pf-to-sp800-53r5-mappings.xlsx` |
| `privacy-1.0` | NIST Privacy Framework | 1.0 | **Official** | Control | 467 | NIST CSRC `csf-pf-to-sp800-53r5-mappings.xlsx` |
| `sp800-171r3` | NIST SP 800-171 Rev 3 (CUI) | 3.0.0 | **Official** | Control | 157 | NIST CPRT `SP_800_171_3_0_0` JSON |
| `iso27001-2022` | ISO/IEC 27001:2022 Annex A (all 93 controls) | 2022 | **Curated** | Control | 164 | Author-curated (IDs + paraphrases only) |
| `iso42001-2023` | ISO/IEC 42001:2023 Annex A (all 38 controls) | 2023 | **Curated** | Control | 65 | Author-curated (IDs + paraphrases only) |
| `ai-rmf-1.0` | NIST AI RMF 1.0 / AI 100-1 (all 72 subcategories) | 1.0 | **Curated** | Control | 144 | Official NIST AI RMF OSCAL IDs + curated mappings |

### Baselines (8 Profiles)
- **NIST SP 800-53B Rev 5 (official NIST):** `sp800-53b-low` (149), `sp800-53b-moderate` (287), `sp800-53b-high` (370), `sp800-53b-privacy` (96)
- **FedRAMP Rev 5 (community-hosted OSCAL Foundation profiles, matching the legacy FedRAMP Rev 5 baseline workbook):** `fedramp-rev5-low` (156), `fedramp-rev5-moderate` (323), `fedramp-rev5-high` (410), `fedramp-rev5-li-saas` (156). FedRAMP now publishes the Consolidated Rules for 2026 ([FedRAMP/rules](https://github.com/FedRAMP/rules)); its Rev 5 control metadata (the `CTL` section) does not list CA-5, which these legacy lists include.

> See [`docs/SOURCES_AND_GAPS.md`](docs/SOURCES_AND_GAPS.md) for every verified retrieval URL, version, and explicit documentation of unavailable legacy upstream files.

---

## Quick Start

```bash
git clone https://github.com/salilkyadav/nist-800-53-mapping-hub.git
cd nist-800-53-mapping-hub
python3 -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
# Wheels and sdists bundle data/ and schemas/, so an installed nist-map works outside the checkout.

# Show catalog & framework summary
nist-map info

# Bidirectional lookup: SP 800-53 -> all frameworks
nist-map lookup AC-2

# Reverse lookup: ISO 27001 -> SP 800-53 Rev 5
nist-map lookup A.5.18 --reverse -f iso27001-2022

# Reverse prefix lookup: every ISO 27001 A.5.x control (trailing * is required)
nist-map lookup 'A.5.*' --reverse -f iso27001-2022

# Official-only lookup (excludes curated mappings)
nist-map lookup AC-2 --official-only

# Derived two-hop transitive mapping (CSF 1.1 -> SP 800-53 -> ISO 27001:2022)
nist-map transitive --from csf-1.1 --to iso27001-2022 --limit 15

# Baseline coverage & gap analysis
nist-map coverage -b fedramp-rev5-moderate -f iso27001-2022

# Official SP 800-53 Rev 4 -> Rev 5 diff (new Supply Chain controls)
nist-map diff --family sr --change-type new

# Evidence-reuse matrix (collect once, satisfy many)
nist-map evidence-reuse -b sp800-53b-moderate --min-frameworks 3

# Run strict data-integrity + OSCAL v1.2.3 JSON Schema validation
nist-map validate --strict
```

### Sample Output

```text
$ nist-map lookup AC-2 --no-family
                       Mappings for AC-2 (9 found)                           
┏━━━━━━━━━━━━━┳━━━━━━━━━━━┳━━━━━━━━━━━┳━━━━━━━━━━━━━━┳━━━━━━━━━━━━┳━━━━━━━━━━━━┓
┃ Framework   ┃ Source ID ┃ SP 800-53 ┃ Relationship ┃ Provenance ┃ Confidence ┃
┡━━━━━━━━━━━━━╇━━━━━━━━━━━╇━━━━━━━━━━━╇━━━━━━━━━━━━━━╇━━━━━━━━━━━━╇━━━━━━━━━━━━┩
│ csf-1.1     │ PR.AC-4   │ AC-2      │ intersects-… │ official   │ high       │
│ csf-1.1     │ DE.CM-3   │ AC-2      │ intersects-… │ official   │ high       │
│ privacy-1.0 │ CT.DM-P1  │ AC-2      │ intersects-… │ official   │ high       │
│ privacy-1.0 │ CT.DM-P2  │ AC-2      │ intersects-… │ official   │ high       │
│ privacy-1.0 │ CT.DM-P3  │ AC-2      │ intersects-… │ official   │ high       │
│ privacy-1.0 │ CT.DM-P4  │ AC-2      │ intersects-… │ official   │ high       │
│ privacy-1.0 │ PR.AC-P4  │ AC-2      │ intersects-… │ official   │ high       │
│ sp800-171r3 │ 03.01.01  │ AC-2      │ subset-of    │ official   │ high       │
│ iso27001-2… │ A.5.18    │ AC-2      │ equivalent-… │ curated    │ high       │
└─────────────┴───────────┴───────────┴──────────────┴────────────┴────────────┘
```

---

## Python Library Usage

```python
from nist_mapping_hub import MappingHub

hub = MappingHub()
mappings = hub.lookup_by_sp800_53("AC-2", include_curated=True)
coverage = hub.baseline_coverage("fedramp-rev5-moderate", "iso27001-2022")
print(f"Direct coverage: {coverage.direct_coverage_pct}%")
```

---

## Exports & Static Explorer

Pre-built artifacts are available under `data/exports/`:
- **OSCAL v1.2.3 (`data/exports/oscal/*.json`):** 7 schema-validated `mapping-collection` files
- **CSV (`data/exports/csv/`):** `all-mappings.csv` + per-framework CSVs
- **Excel (`data/exports/xlsx/nist-800-53-mapping-hub.xlsx`):** Multi-sheet workbook with Summary + per-framework tabs
- **Markdown (`data/exports/markdown/*.md`):** Audit-ready crosswalk tables with provenance headers
- **Static HTML Explorer (`docs/index.html`):** Zero-dependency interactive browser search & filter ready for GitHub Pages

---

## Governance & Documentation

- [Mapping Methodology](docs/METHODOLOGY.md)
- [Data Dictionary](docs/DATA_DICTIONARY.md)
- [Versioning & Release Policy](docs/VERSIONING_POLICY.md)
- [Reviewer QA Checklist](docs/QA_CHECKLIST.md)
- [Verified Sources & Documented Gaps](docs/SOURCES_AND_GAPS.md)
- [Contributing & Mapping Review Process](CONTRIBUTING.md)
- [CI workflow](.github/workflows/ci.yml) and [optional GitHub Pages setup](docs/ci/README.md)
- [Security & Data Integrity Policy](SECURITY.md)
- [Citation Metadata](CITATION.cff)

---

## Related Projects

Part of an open-source GRC and security-engineering suite maintained by [Salil Kumar Yadav](https://github.com/salilkyadav):

- [`salilkyadav/iso27001-42001-crosswalk`](https://github.com/salilkyadav/iso27001-42001-crosswalk) — Dedicated ISO/IEC 27001:2022 and ISO/IEC 42001:2023 Annex A crosswalk, gap reporter, and Statement of Applicability starter.
- [`salilkyadav/oscal-starter-kit`](https://github.com/salilkyadav/oscal-starter-kit) — End-to-end OSCAL v1.2.3 learning kit walking one example system across all eight OSCAL models.
- [`salilkyadav/cbom-pqc-readiness`](https://github.com/salilkyadav/cbom-pqc-readiness) — CycloneDX CBOM and post-quantum cryptography readiness toolkit mapped to NIST deprecation timelines and CNSA 2.0.

---

## Licensing

- **Code & Tooling:** Licensed under the [Apache License 2.0](LICENSE).
- **Curated Mapping Data & Documentation:** Licensed under [CC BY 4.0](LICENSE-DATA).
- **NIST & FedRAMP Derived Data:** U.S. Government works in the **Public Domain** (17 U.S.C. § 105). The FedRAMP baseline lists are U.S. Government data redistributed by the OSCAL Foundation.
