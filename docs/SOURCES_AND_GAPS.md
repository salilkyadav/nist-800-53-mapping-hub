# Verified Authoritative Sources & Documented Gaps

All upstream sources below were retrieved and verified on **2026-12-30**.

## 1. Verified & Downloaded Primary Sources

| Artifact | Authority | Verified Version | Retrieval URL | Status |
| :--- | :--- | :--- | :--- | :--- |
| NIST SP 800-53 Rev 5 OSCAL Catalog | NIST (`usnistgov/oscal-content`) | **5.2.0** (last-modified 2026-10-22) | `https://raw.githubusercontent.com/usnistgov/oscal-content/main/nist.gov/SP800-53/rev5/json/NIST_SP-800-53_rev5_catalog-min.json` | Downloaded & verified (1,196 controls) |
| NIST SP 800-53 Rev 5 CPRT Export | NIST CSRC CPRT | **5.2.0** (`SP_800_53_5_2_0`) | `https://csrc.nist.gov/extensions/nudp/services/json/nudp/framework/version/sp_800_53_5_2_0/export/json?element=all` | Downloaded & verified |
| NIST SP 800-53 Rev 4 OSCAL Catalog | NIST (`usnistgov/oscal-content`) | 2015-01-22 | `https://raw.githubusercontent.com/usnistgov/oscal-content/main/nist.gov/SP800-53/rev4/json/NIST_SP-800-53_rev4_catalog-min.json` | Downloaded & verified |
| NIST SP 800-53B Rev 5 Baselines | NIST (`usnistgov/oscal-content`) | **5.2.0** (Low/Mod/High/Privacy) | `https://raw.githubusercontent.com/usnistgov/oscal-content/main/nist.gov/SP800-53/rev5/json/NIST_SP-800-53_rev5_{LOW,MODERATE,HIGH,PRIVACY}-baseline_profile-min.json` | Downloaded & verified (149/287/370/96) |
| FedRAMP Rev 5 OSCAL Baselines | OSCAL Foundation (community organization; not FedRAMP/GSA) | `fedramp-3.0.0rc1-oscal-1.1.2` | `https://raw.githubusercontent.com/OSCAL-Foundation/fedramp-resources/main/baselines/rev5/json/FedRAMP_rev5_{LOW,MODERATE,HIGH,LI-SaaS}-baseline_profile.json` | Downloaded & verified (156/323/410/156) |
| NIST CSF 2.0 -> SP 800-53 CPRT | NIST CSRC CPRT | **2.0.0** (`CSF_2_0_0`) | `https://csrc.nist.gov/extensions/nudp/services/json/nudp/framework/version/csf_2_0_0/export/json?element=all` | Downloaded & verified (408 family-level mappings) |
| NIST SP 800-171 Rev 3 -> SP 800-53 CPRT | NIST CSRC CPRT | **3.0.0** (`SP_800_171_3_0_0`) | `https://csrc.nist.gov/extensions/nudp/services/json/nudp/framework/version/sp_800_171_3_0_0/export/json?element=all` | Downloaded & verified (157 control-level mappings) |
| NIST CSF 1.1 & Privacy Framework 1.0 Workbook | NIST CSRC | Rev 5 Update 1 | `https://csrc.nist.gov/files/pubs/sp/800/53/r5/upd1/final/docs/csf-pf-to-sp800-53r5-mappings.xlsx` | Downloaded & verified (495 CSF 1.1 + 467 PF 1.0 mappings) |
| NIST SP 800-53 Rev 4 -> Rev 5 Comparison Workbook | NIST CSRC | Rev 5 Update 1 | `https://csrc.nist.gov/files/pubs/sp/800/53/r5/upd1/final/docs/sp800-53r4-to-r5-comparison-workbook.xlsx` | Downloaded & verified (1,189 diff entries) |
| NIST AI RMF 1.0 OSCAL Catalog | NIST (`usnistgov/oscal-content`) | **1.0.0** (`AI100-1`) | `https://raw.githubusercontent.com/usnistgov/oscal-content/main/nist.gov/AI100-1/ver1/json/NIST_AI-RMF_v1_catalog-min.json` | Downloaded & verified (72 leaf subcategories) |
| Official OSCAL Mapping Schema | NIST (`usnistgov/OSCAL`) | **v1.2.3** | `https://github.com/usnistgov/OSCAL/releases/download/v1.2.3/oscal_mapping_schema.json` | Downloaded & verified |

## 2. Unavailable or Changed Upstream Sources (Explicitly Documented, Never Fabricated)

1. **`GSA/fedramp-automation` (HTTP 404):** The legacy `GSA/fedramp-automation` GitHub repository returned HTTP 404 on 2026-12-30. The Rev 5 OSCAL baseline profiles used here come from `OSCAL-Foundation/fedramp-resources` (`baselines/rev5/json/`). The OSCAL Foundation is a community organization, not FedRAMP or GSA, so these profiles are labelled `community-hosted`, not official. Their control lists were checked against the legacy FedRAMP Rev 5 Security Controls Baseline workbook published by FedRAMP at `FedRAMP/docs-legacy` (`overrides/assets/LEGACY FedRAMP_Security_Controls_Baseline.xlsx`, marked legacy on 2026-06-23): Low 156, Moderate 323, High 410 and LI-SaaS 156 all match exactly.
   - **Current FedRAMP publication:** FedRAMP now publishes the Consolidated Rules for 2026 as machine-readable JSON at `FedRAMP/rules` (`fedramp-consolidated-rules.json`, linked from https://www.fedramp.gov/2026/sources/rules/). It covers both Rev5 certification classes (B, C, D) and FedRAMP 20x classes (A, B, C). Its `CTL` section lists 409 Rev 5 controls; compared with the legacy lists, CA-5 is absent, so the `CTL` MUST sets are Low 155, Moderate 322 and High 409. This repository keeps the legacy Rev 5 baseline lists and does not yet model the 2026 consolidated rules or 20x Key Security Indicators.
2. **NIST SP 800-53 Rev 5 to ISO/IEC 27001 official file (HTTP 404):** Legacy CSRC paths for `sp800-53r5-to-iso-27001-mapping.{docx,xlsx}` returned HTTP 404 on `csrc.nist.gov`, and that legacy document targeted ISO/IEC 27001:2013 rather than ISO/IEC 27001:2022. Rather than fabricating an "official" claim, this repository provides a complete, transparent **author-curated** mapping for all 93 **ISO/IEC 27001:2022** Annex A controls under `data/mappings/curated/`.
3. **NIST CSF 2.0 CPRT Granularity:** Official NIST CPRT `CSF_2_0_0` `external_reference` links to `SP_800_53_5_1_1` are published at the **control-family** level (408 mappings). To preserve control-level analytical power (for transitive mapping and evidence reuse), this repository also includes the official NIST control-level **CSF 1.1** workbook mappings (495 mappings) alongside CSF 2.0.
4. **NIST AI RMF 1.0 -> SP 800-53 Rev 5:** NIST's AI Resource Center (`airc.nist.gov/airmf-resources/crosswalks/`) publishes PDF crosswalks to ISO/IEC 23894, ISO/IEC 42001, and OECD, but no official machine-readable JSON crosswalk to SP 800-53 Rev 5. We use NIST's official public-domain AI RMF 1.0 OSCAL catalog IDs and clearly label the SP 800-53 mappings as `curated`.

## Source integrity

`docs/source-checksums.sha256` records SHA-256 checksums of every upstream file downloaded by `scripts/fetch_sources.sh`, including the OSCAL mapping schema. The fetch script verifies the downloads against this manifest and exits with status 3 if any file differs, which signals that an upstream source changed and the data should be reviewed before rebuilding.

## Lookup behavior

`nist-map lookup` exits with status 1 when no mapping matches. Reverse lookup matches the source control id exactly; append `*` to match a prefix, for example `A.5.*`.

