# Changelog

Every pathway file says which rules it follows in `schema_version`. A file without that field follows 0.9.
Lift older files with `python3 scripts/migrate.py file.yaml`.

## Skill (not a schema change)

- `fairagro-modular-training-material` example: revised by Sophie Boße (more links between stages, ind-1 counts slides, evidence for out-3); legacy `indicator` fields removed; xlsx rebuilt, index entry updated.
- `ceplas-policy` example: indicators and evidence for oc-1, oc-3, oc-4, im-1 and im-3 (contributed by Dominik Brilhaus, PR #1); xlsx rebuilt from the YAML, index entry updated.
- New example `software-galaxy-eu` (Galaxy Europe, software_service / workflow_platform), the first software service example; YAML and xlsx, entry in `references/index.md`.
- The generator of the schema references is now part of the repository: `scripts/schema_source.py` is the single source of fields, descriptions, labels, types and value descriptions; `scripts/build_refs.py` regenerates `schema.json`, `schema.md`, the README field table and the Excel template from it.
- `schema.json`: every field has a display `label` (e.g. "Change in", "ID", "Data for indicators") so that user interfaces such as the Impact Pathway Editor can take their field names from the schema. Fields, values and rules are unchanged.
- Field and type descriptions revised (clearer wording, examples for ids, ELIXIR impact-area link, licence with URL); fields, values and rules are unchanged. Same text in `schema.md`, `schema.json`, the README table and the template.
- FAIRagro training material example: 13 stray `indicator` fields (old combined indicator names from the template column "indicator") removed. `validate.py` now warns about unknown fields at every level, and `convert_template.py` reads a Chain column "indicator" as `indicators`.
- Every question explains the field in plain words (from its schema description) with a short example; the field name appears in brackets at most. Every value of every list has a one-line description (`value_descriptions` in `schema.json`, "Value lists" in `schema.md`), shown with each option.
- The interview lets people pick rather than type: value lists and the skill's own suggestions (entries, indicators, evidence) are offered as a numbered checklist plus a machine-readable `choices` block that clients can render as checkboxes (`references/choices.md`). Works without any client- or model-specific feature.
- `migrate.py`: a new evidence gets "(for <indicator>)" added when another evidence of the entry has the same description, so nothing merges on the way through the template.

## 0.11 (2026-12-10)

Breaking changes (0.10 files fail validation until migrated with `scripts/migrate.py`):

- Indicators and evidence are linked. An indicator has `id` (required, unique in the file, e.g. `ind-1`), `name`, `type`, `unit`, `limitations` and `catalog_ref`.
- Evidence can point to one or more indicators of the same entry with `indicator_ref` (optional) and carries `data_source`, `collection_method`, `availability` and `effort`, which moved from the indicator. `limitations` is on both: weaknesses of the measure on the indicator, of the data on the evidence.
- Template, sheet Indicator details: new columns `id` (indicator rows) and `indicator_ref` (evidence rows); the data columns are for evidence rows. The Check column flags missing ids and columns filled for the wrong item.
- `migrate.py` 0.10 -> 0.11 gives indicators ids and moves their data attributes to the matching evidence (same description as the data source, or the only evidence of an entry with one indicator), otherwise to a new evidence. `convert_template.py` does the same for older template copies.
- All examples migrated; their spreadsheets rebuilt in the 0.11 template.
- Examples follow the one-value rule: double indicators split (e!DAL-PGP, Summer School, FAIRagro training material) or renamed (CEPLAS, FAIRagro training material); `validate.py` gives 0 warnings on all examples.
- The one-value check treats `/` in a unit as a rate ("EUR / user"), not as two values.
- `migrate.py` also repairs files already at the current version: missing entry and indicator ids, data attributes left on an indicator.
- New examples: BioHackathon Germany 2026 (built with the skill and a chat client) and FAIRagro Metadata Decision Tree (self-learning material).
- New example: FAIRagro Ambassador Network (first example with evidence linked to two indicators at once).
- `convert_template.py`: when lifting an older template, data attributes go to an existing evidence named like the data source instead of a new one.

## 0.10 (2026-12-09)

Breaking changes (0.9 files fail validation until migrated):

- New required top-level field `schema_version`, written in quotes: `schema_version: "0.10"`.
- `id` is required on every pathway entry: inputs (new field), activities, outputs, outcomes and impacts.
- Type `training_materials` moved from category `training` to the new category `training_material`.

Additions:

- Type `selflearning_material` (only in drafts of 0.10) is now `self_learning_material`; `migrate.py` and `convert_template.py` fix the old name, `validate.py` points to it.
- Sharper descriptions separate the type `partnership` from the input kind `partnership` and from the type `network`.
- Every example is also stored as a filled Excel template (`references/examples/*.xlsx`, in the current template), rebuilt from the YAML with `scripts/build_example_xlsx.py`.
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
