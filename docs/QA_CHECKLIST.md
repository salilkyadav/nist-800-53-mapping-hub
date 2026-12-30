# Mapping Review & QA Checklist

Reviewers must verify every item below before approving a mapping PR:

## Provenance & Sources
- [ ] Official mappings reside in `data/mappings/official/` and cite a verified primary URL, version, and `retrieved_date`.
- [ ] Curated mappings reside in `data/mappings/curated/` and clearly set `provenance_class: "curated"`.
- [ ] No official mapping has been silently modified; any author refinement is placed in a curated overlay or documented explicitly.

## Copyright & Legal Hygiene
- [ ] Zero verbatim ISO/IEC normative text or copyrighted standard titles appear anywhere in the diff.
- [ ] ISO control titles are original, concise functional paraphrases.
- [ ] No employer, organization, military, or personal PII appears in metadata or rationales.

## Technical & Semantic Accuracy
- [ ] Every `target_sp800_53_id` exists in `data/catalog/sp800-53-rev5.2.0-index.json`.
- [ ] No curated mapping targets a `withdrawn` SP 800-53 control.
- [ ] OLIR/OSCAL `relationship` values accurately reflect directionality (`subset-of` vs `superset-of` vs `equivalent-to` vs `intersects-with`).
- [ ] Every mapping includes a substantive, auditable `rationale`.

## Automated Gates
- [ ] `python scripts/build_all.py` regenerates all OSCAL, CSV, XLSX, Markdown, and HTML exports cleanly.
- [ ] `nist-map validate --strict` exits 0 with 0 errors.
- [ ] `pytest` passes 100% with no regressions in coverage.
- [ ] `CHANGELOG.md` is updated.
