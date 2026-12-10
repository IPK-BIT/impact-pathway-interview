# Changelog

Every pathway file says which rules it follows in `schema_version`. A file without that field follows 0.9.
Lift older files with `python3 scripts/migrate.py file.yaml`.

## 0.10 (2026-12-09)

Breaking changes (0.9 files fail validation until migrated):

- New required top-level field `schema_version`, written in quotes: `schema_version: "0.10"`.
- `id` is required on every pathway entry: inputs (new field), activities, outputs, outcomes and impacts.
- Type `training_materials` moved from category `training` to the new category `training_material`.

Additions:

- Type `selflearning_material` (only in drafts of 0.10) is now `self_learning_material`; `migrate.py` and `convert_template.py` fix the old name, `validate.py` points to it.
- Sharper descriptions separate the type `partnership` from the input kind `partnership` and from the type `network`.
- Every example is also stored as a filled Excel template (`references/examples/*.xlsx`, participant template v0.9, or the current template when an example uses values the old drop-down lists do not offer, e.g. new types or more than one purpose), rebuilt from the YAML with `scripts/build_example_xlsx.py`.
- One indicator = one value with one unit: rule in SKILL.md, and `validate.py` warns when an indicator name or unit looks like two values.
- Every type has a one-line description (sheet Lists, column `type_description`; `schema.json` types; `schema.md`).
- Category `training_material` with the types `training_materials`, `teaching_material`, `self_learning_material` and `didactic_material` (all continuous).
- Type `partnership` in category `community_engagement` (continuous).
- `scripts/migrate.py` lifts 0.9 files: adds `schema_version`, moves `training_materials` to `training_material`, adds missing ids.
- `convert_template.py` checks values against `references/schema.json` instead of the uploaded file's Lists sheet, warns about older template copies, lifts `training_materials` and ignores `*` in column headers.
- Missing ids and missing indicator `type` are always errors, in `validate.py`, `convert_template.py` and `yaml_to_template.py`. In the template every indicator needs a row in sheet Indicator details with its `indicator_type`.
- `convert_template.py` also checks the values in sheet Indicator details (evidence_type, collection_method, availability, effort) and warns when evidence fields are filled on an indicator row.
- New examples: CEPLAS research data policy (Dominik), FAIRagro modular training material (Sophie) FAIRagro FAIRness and Openness Commitment and UniProt (ex post, with measured values from a cost-benefit analysis).
- Lists in template cells are split only outside parentheses, so `(EMBL-EBI; SIB; PIR)` stays one entry.
- Template round trip for pathways with many links: `yaml_to_template.py` writes an entry that needs a second row without its indicators and evidence, and `convert_template.py` treats rows with the same description at the same stage as one entry.
- The Excel template carries its version (sheet Lists, column `schema_version`, and the subtitle on Start here).

## 0.9

First version used at the hackathon. No `schema_version` field.
