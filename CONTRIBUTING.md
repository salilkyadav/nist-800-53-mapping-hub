# Contributing to NIST SP 800-53 Mapping Hub

Thank you for helping make this control-mapping hub more accurate, traceable, and useful
for enterprises, auditors, government bodies, and academic researchers.

## Core Principles

1. **Authoritative sources first:** Never fabricate or guess official mappings. Every official mapping must link to a verifiable primary source URL, version, and retrieval date.
2. **Strict provenance separation:** Official primary-source mappings live in `data/mappings/official/`. Author/community-curated mappings live in `data/mappings/curated/` and must include a clear per-mapping rationale.
3. **Copyright compliance:** Never submit verbatim copyrighted text from ISO/IEC or other commercial standards. Control identifiers and original functional paraphrases only.
4. **Zero dangling IDs:** Every `target_sp800_53_id` must exist in the official NIST SP 800-53 Rev 5.2.0 OSCAL catalog. Curated mappings must not target withdrawn controls.

## Mapping Review Process

All mapping additions, corrections, and disputes follow a four-stage review workflow:

1. **Proposal or Dispute:** Open an issue using the **Mapping Dispute** or **New Framework** template, citing the exact control IDs, proposed OLIR/OSCAL relationship (`equivalent-to`, `subset-of`, `superset-of`, `intersects-with`), and authoritative rationale.
2. **Automated Validation:** Submit a PR updating the source JSON (or `scripts/curated_definitions.py`) and regenerate exports with `python scripts/build_all.py`. All automated checks must pass:
   - `nist-map validate --strict` (0 errors: no dangling IDs, no duplicates, full OSCAL v1.2.3 schema compliance)
   - `pytest` (100% test pass)
3. **Peer & QA Review:** A maintainer reviews the PR against `docs/QA_CHECKLIST.md`, verifying copyright cleanliness, relationship semantics, and provenance metadata.
4. **Versioned Release:** Accepted mapping changes are recorded in `CHANGELOG.md` following `docs/VERSIONING_POLICY.md`.

## Local Development

```bash
make install
make test
make validate
```
