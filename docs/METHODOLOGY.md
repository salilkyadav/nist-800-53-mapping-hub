# Control Mapping Methodology

This document defines how control mappings in **NIST SP 800-53 Mapping Hub** are sourced,
classified, reviewed, validated, and versioned so that enterprises, auditors, government
agencies, and academic researchers can rely on them with full traceability.

## 1. Hub-and-Spoke Architecture

**NIST SP 800-53 Rev 5 (Release 5.2.0)** serves as the authoritative hub catalog:
- 20 control families
- 1,196 total controls (1,014 active, 182 withdrawn)
- Canonical control IDs use OSCAL lowercase format (`ac-1`, `ac-2.1`), with human-readable display formatting (`AC-1`, `AC-2(1)`).

External frameworks are mapped as spokes to SP 800-53 Rev 5. This avoids quadratic `O(N^2)`
crosswalk maintenance while enabling controlled two-hop transitive derivation.

## 2. Provenance Classes (Strict Separation)

Every dataset and every individual mapping record carries an explicit `provenance_class`:

| Class | Directory | Meaning | Audit Reliance |
| :--- | :--- | :--- | :--- |
| `official` | `data/mappings/official/` | Extracted verbatim from an authoritative primary publisher (NIST CPRT JSON, NIST CSRC workbooks, official OSCAL profiles) with verified URL, version, and retrieval date. | High — primary authoritative source. |
| `curated` | `data/mappings/curated/` | Independently authored or community-reviewed functional crosswalk with explicit per-mapping rationale. | Medium — review rationale before audit sign-off. |
| `derived` | Computed at runtime only | Two-hop transitive mapping (`Framework A -> SP 800-53 -> Framework B`). Never stored as primary ground truth. | Low/Medium — requires SME validation; confidence is automatically capped. |

## 3. Relationship Vocabulary (OLIR / OSCAL)

All mappings use the standard NIST OLIR / OSCAL v1.2 relationship vocabulary:
- `equivalent-to` / `equal`: Both controls address substantially the same security/privacy objective and scope.
- `subset-of`: The source control's scope is narrower than the target SP 800-53 control (e.g., SP 800-171 Rev 3 CUI requirements derived from SP 800-53).
- `superset-of`: The source control encompasses the target SP 800-53 control plus additional requirements.
- `intersects-with`: Meaningful functional overlap exists, but neither control fully subsumes the other.
- `no-relationship`: Explicitly recorded absence of functional overlap (used when resolving disputes).

## 4. Transitive Mapping Rules

When deriving `Framework A -> Framework B` via SP 800-53 Rev 5:
1. Only **control-level** mappings (`target_granularity == "control"`) are joined; family-level mappings (such as NIST CPRT CSF 2.0 family references) are excluded to avoid false-positive fan-out.
2. Relationship composition is conservative: any hop involving `intersects-with` yields `intersects-with`.
3. Confidence is strictly capped: two official high-confidence hops yield at most `medium`; any hop involving a curated mapping yields `low`.
4. Every derived output carries an explicit warning requiring SME validation.

## 5. Copyright & Legal Hygiene

- **NIST & FedRAMP content:** Public domain (U.S. Government works under 17 U.S.C. § 105).
- **ISO/IEC standards (27001:2022, 42001:2023):** Copyrighted by ISO/IEC. Only control identifiers and original, independently written functional paraphrases are stored. Verbatim ISO normative text is prohibited.

## 6. Automated Integrity Gates

Before any release or PR merge, `nist-map validate --strict` enforces:
- Zero dangling SP 800-53 control or family IDs (validated against the official NIST OSCAL Rev 5.2.0 catalog)
- Zero curated mappings targeting withdrawn SP 800-53 controls
- Zero duplicate `mapping_id` values or duplicate `(framework_id, source_control_id, target_sp800_53_id)` tuples
- Complete provenance metadata and non-empty rationale on every record
- 100% pass against the official NIST **OSCAL v1.2.3** `oscal_mapping_schema.json`
