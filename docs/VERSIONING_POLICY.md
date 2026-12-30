# Versioning & Release Policy

This repository applies **Semantic Versioning 2.0.0** (`MAJOR.MINOR.PATCH`) to both the
Python library/CLI and the mapping datasets.

## SemVer Rules for Mapping Data

- **MAJOR (`X.0.0`):**
  - Breaking change to the canonical JSON schema, CSV column names, or CLI flags
  - Upgrade to a new major revision of NIST SP 800-53 (e.g., Rev 5 -> Rev 6)
  - Removal or renaming of a supported `framework_id` or `baseline` key
- **MINOR (`0.Y.0`):**
  - Addition of a new framework crosswalk or baseline profile
  - Upstream NIST SP 800-53 minor release update (e.g., Release 5.2.0 -> 5.3.0)
  - Non-breaking additions to CLI subcommands or optional JSON output fields
- **PATCH (`0.0.Z`):**
  - Correction of individual curated mapping relationships, rationales, or typos
  - Resolution of a community Mapping Dispute issue
  - Bug fixes in exporters or integrity checks

## Upstream NIST Release Tracking

When NIST publishes a new SP 800-53 release or CPRT update:
1. Run `bash scripts/fetch_sources.sh` to refresh `.sources/`.
2. Run `python scripts/build_all.py` to rebuild all indexes, mappings, and exports.
3. Review `git diff data/` and verify `nist-map validate --strict` and `pytest` pass.
4. Document the upstream version change and retrieval date in `CHANGELOG.md` and `docs/SOURCES_AND_GAPS.md`.
