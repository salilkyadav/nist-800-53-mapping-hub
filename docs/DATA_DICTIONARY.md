# Data Dictionary

## 1. Canonical Mapping JSON Format (`data/mappings/{official,curated}/*.json`)

Each framework file contains three top-level keys: `framework`, `provenance`, and `mappings`.

### `framework` Object
| Field | Type | Required | Description |
| :--- | :--- | :--- | :--- |
| `id` | string | Yes | Unique slug identifier (e.g., `csf-2.0`, `iso27001-2022`). |
| `name` | string | Yes | Full framework title. |
| `version` | string | Yes | Framework edition or release version. |
| `catalog_href` | URI | Yes | Authoritative reference URL for the source framework catalog. |

### `provenance` Object
| Field | Type | Required | Description |
| :--- | :--- | :--- | :--- |
| `source_document` | string | Yes | Exact title of the upstream source document or curated dataset. |
| `source_version` | string | Yes | Version string of the source document. |
| `source_url` | URI | Yes | Verified download or reference URL. |
| `retrieved_date` | YYYY-MM-DD | Yes | ISO 8601 date when the upstream source was retrieved. |
| `provenance_class` | enum | Yes | `official` or `curated`. |
| `authority` | string | Yes | Publishing authority (e.g., NIST, or maintainer for curated). |
| `license` | string | Yes | Data license (Public Domain or CC BY 4.0). |
| `method` | enum | Yes | OSCAL provenance method: `human`, `automation`, or `hybrid`. |
| `matching_rationale` | enum | Yes | OSCAL rationale: `syntactic`, `semantic`, or `functional`. |

### `mappings[]` Record
| Field | Type | Required | Description |
| :--- | :--- | :--- | :--- |
| `mapping_id` | string | Yes | Globally unique mapping identifier (e.g., `csf2-0001`). |
| `source_control_id` | string | Yes | External framework control identifier (e.g., `DE.CM-03`, `A.5.18`, `03.01.01`). |
| `source_control_title` | string | Yes | Official public-domain title (NIST) or original functional paraphrase (ISO). |
| `target_sp800_53_id` | string | Yes | Canonical OSCAL SP 800-53 Rev 5 ID (`ac-2`, `ac-2.3`, or family `ia`). |
| `target_granularity` | enum | Yes | `control` or `control-family`. |
| `relationship` | enum | Yes | `equivalent-to`, `equal`, `subset-of`, `superset-of`, `intersects-with`, `no-relationship`. |
| `confidence` | enum | Yes | `high`, `medium`, or `low`. |
| `rationale` | string | Yes | Traceable justification for the mapping. |

## 2. OSCAL v1.2.3 Export (`data/exports/oscal/*.json`)

Every framework is exported as a schema-valid OSCAL `mapping-collection` (`oscal-version: "1.2.3"`)
with deterministic RFC 4122 UUIDv5 identifiers so diffs between releases are minimal and auditable.

- Custom properties (`provenance-class`, `confidence`, `source-document`, `source-version`, `retrieved-date`, `data-license`, `target-granularity`) carry the namespace `https://github.com/salilkyadav/nist-800-53-mapping-hub/ns`, because OSCAL reserves un-namespaced property names.
- The single `mapping` is emitted as an object rather than a one-item array, which OSCAL 1.2.3 permits and oscal-cli 3.2.0 requires.
- SP 800-171 Rev 3 source `id-ref` values use the NIST OSCAL catalog control ids (for example `SP_800_171_03.01.01`); the canonical JSON and CSV keep the published requirement identifiers (`03.01.01`).
- CSF 2.0 family-level targets use the family id (for example `ac`) with `target-granularity: control-family`. OSCAL mapping items only allow the types `control` and `statement`, so these references point at a family rather than a control.
