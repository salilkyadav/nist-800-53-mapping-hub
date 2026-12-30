#!/usr/bin/env bash
# Reproducibly fetch primary-source NIST artifacts and community-hosted FedRAMP Rev 5 OSCAL baseline profiles into .sources/
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
SRC_DIR="$ROOT_DIR/.sources"
mkdir -p "$SRC_DIR/fedramp" "$ROOT_DIR/schemas/v1.2.3"

echo "[1/5] Downloading official NIST CPRT JSON exports..."
curl -fsSL "https://csrc.nist.gov/extensions/nudp/services/json/nudp/framework/version/sp_800_53_5_2_0/export/json?element=all" -o "$SRC_DIR/cprt_sp_800_53_5_2_0.json"
curl -fsSL "https://csrc.nist.gov/extensions/nudp/services/json/nudp/framework/version/csf_2_0_0/export/json?element=all" -o "$SRC_DIR/cprt_csf_2_0_0.json"
curl -fsSL "https://csrc.nist.gov/extensions/nudp/services/json/nudp/framework/version/pf_1_0_0/export/json?element=all" -o "$SRC_DIR/cprt_pf_1_0_0.json"
curl -fsSL "https://csrc.nist.gov/extensions/nudp/services/json/nudp/framework/version/sp_800_171_3_0_0/export/json?element=all" -o "$SRC_DIR/cprt_sp_800_171_3_0_0.json"

echo "[2/5] Downloading official NIST SP 800-53 comparison and crosswalk workbooks..."
curl -fsSL "https://csrc.nist.gov/files/pubs/sp/800/53/r5/upd1/final/docs/sp800-53r4-to-r5-comparison-workbook.xlsx" -o "$SRC_DIR/sp800-53r4-to-r5-comparison-workbook.xlsx"
curl -fsSL "https://csrc.nist.gov/files/pubs/sp/800/53/r5/upd1/final/docs/csf-pf-to-sp800-53r5-mappings.xlsx" -o "$SRC_DIR/csf-pf-to-sp800-53r5-mappings.xlsx"

echo "[3/5] Downloading official NIST OSCAL catalogs and SP 800-53B baselines..."
OSCAL_BASE="https://raw.githubusercontent.com/usnistgov/oscal-content/main/nist.gov"
curl -fsSL "$OSCAL_BASE/SP800-53/rev5/json/NIST_SP-800-53_rev5_catalog-min.json" -o "$SRC_DIR/oscal_sp800-53_rev5_catalog.json"
curl -fsSL "$OSCAL_BASE/SP800-53/rev5/json/NIST_SP-800-53_rev5_LOW-baseline_profile-min.json" -o "$SRC_DIR/oscal_sp800-53_rev5_LOW.json"
curl -fsSL "$OSCAL_BASE/SP800-53/rev5/json/NIST_SP-800-53_rev5_MODERATE-baseline_profile-min.json" -o "$SRC_DIR/oscal_sp800-53_rev5_MODERATE.json"
curl -fsSL "$OSCAL_BASE/SP800-53/rev5/json/NIST_SP-800-53_rev5_HIGH-baseline_profile-min.json" -o "$SRC_DIR/oscal_sp800-53_rev5_HIGH.json"
curl -fsSL "$OSCAL_BASE/SP800-53/rev5/json/NIST_SP-800-53_rev5_PRIVACY-baseline_profile-min.json" -o "$SRC_DIR/oscal_sp800-53_rev5_PRIVACY.json"
curl -fsSL "$OSCAL_BASE/SP800-53/rev4/json/NIST_SP-800-53_rev4_catalog-min.json" -o "$SRC_DIR/oscal_sp800-53_rev4_catalog.json"
curl -fsSL "$OSCAL_BASE/CSF/v2.0/json/NIST_CSF_v2.0_catalog-min.json" -o "$SRC_DIR/oscal_csf_v2.0_catalog.json"
curl -fsSL "$OSCAL_BASE/SP800-171/rev3/json/NIST_SP800-171_rev3_catalog-min.json" -o "$SRC_DIR/oscal_sp800-171_rev3_catalog.json"
curl -fsSL "$OSCAL_BASE/AI100-1/ver1/json/NIST_AI-RMF_v1_catalog-min.json" -o "$SRC_DIR/oscal_ai_rmf_v1_catalog.json"

echo "[4/5] Downloading FedRAMP Rev 5 OSCAL baseline profiles (OSCAL-Foundation/fedramp-resources)..."
FED_BASE="https://raw.githubusercontent.com/OSCAL-Foundation/fedramp-resources/main/baselines/rev5/json"
curl -fsSL "$FED_BASE/FedRAMP_rev5_LOW-baseline_profile.json" -o "$SRC_DIR/fedramp/FedRAMP_rev5_LOW-baseline_profile.json"
curl -fsSL "$FED_BASE/FedRAMP_rev5_MODERATE-baseline_profile.json" -o "$SRC_DIR/fedramp/FedRAMP_rev5_MODERATE-baseline_profile.json"
curl -fsSL "$FED_BASE/FedRAMP_rev5_HIGH-baseline_profile.json" -o "$SRC_DIR/fedramp/FedRAMP_rev5_HIGH-baseline_profile.json"
curl -fsSL "$FED_BASE/FedRAMP_rev5_LI-SaaS-baseline_profile.json" -o "$SRC_DIR/fedramp/FedRAMP_rev5_LI-SaaS-baseline_profile.json"

echo "[5/5] Downloading official OSCAL v1.2.3 mapping-collection JSON Schema..."
curl -fsSL "https://github.com/usnistgov/OSCAL/releases/download/v1.2.3/oscal_mapping_schema.json" -o "$ROOT_DIR/schemas/v1.2.3/oscal_mapping_schema.json"

echo "[verify] Checking downloaded sources against docs/source-checksums.sha256..."
if (cd "$ROOT_DIR" && sha256sum --check --quiet docs/source-checksums.sha256); then
  echo "All source checksums match."
else
  echo "WARNING: one or more downloaded sources differ from docs/source-checksums.sha256 (upstream may have changed)." >&2
  exit 3
fi

echo "Done. Sources downloaded to $SRC_DIR."
