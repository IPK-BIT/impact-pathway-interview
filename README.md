# impact-pathway-interview

A Claude skill that interviews people about the impact of research data services and activities (repositories, trainings, tools, helpdesks, community work) and builds impact pathways from inputs to impacts, with indicators and evidence.

Developed in the project "Developing Reusable Impact Pathways for Research Data Services and Activities" at the 5th BioHackathon Germany (de.NBI, Göttingen, December 2026).

## What it does

- **Flow A, from impact to service:** someone wants a certain impact and gets suggestions for services and activities that could achieve it.
- **Flow B, from service to impact:** someone has a service or activity and is guided through describing its pathway (inputs → activities → outputs → outcomes → impacts) and choosing indicators and evidence.
- **Template check:** a filled Excel template is converted to YAML and checked against the schema.

## Contents

| Path | Purpose |
|---|---|
| `SKILL.md` | Instructions for Claude: flows, interview rules, output format |
| `references/schema.md`, `references/schema.json` | Impact pathway schema v0.11 |
| `references/index.md` | Index of the example pathways |
| `references/examples/*.yaml`, `*.xlsx` | Example pathways as YAML (master) and as filled current template (built with `scripts/build_example_xlsx.py`) (e!DAL-PGP repository, summer school training, CEPLAS research data policy, FAIRagro modular training material, FAIRagro commitment, UniProt, FAIRagro Ambassador Network, BioHackathon Germany 2026, FAIRagro Metadata Decision Tree) |
| `references/choices.md` | How the skill offers choices (checklist plus `choices` block) |
| `scripts/validate.py` | Validates a pathway YAML against the schema |
| `scripts/convert_template.py` | Filled Excel template → YAML plus check report |
| `scripts/yaml_to_template.py` | Pathway YAML → filled Excel template |
| `scripts/build_example_xlsx.py` | Rebuilds the Excel view of every example from its YAML |
| `scripts/migrate.py` | Lifts an older pathway YAML to the current schema version |
| `CHANGELOG.md` | Schema versions and breaking changes |
| `assets/impact_pathway_template.xlsx` | Empty template to hand out |

## Schema fields (version 0.11)

The same table as on the project page. 58 fields: 20 required, 4 required if used (once their parent part, e.g. an indicator, is listed), 34 optional. Value lists with a description per value are in `references/schema.md`; the machine-readable form is `references/schema.json`.

| Block | Field | Required | Description | Allowed values |
|---|---|---|---|---|
| file (top level) | `schema_version` | required | Version of the schema rules the file follows. Set automatically by the template conversion and by migrate.py; files without it are treated as 0.9. | fixed value, currently "0.10" |
| service_activity_metadata | `title` | required | Name of the service or activity; also the title of the pathway. | free text |
| service_activity_metadata | `category` | required | Broad category of the service or activity. A field of its own, chosen first in the entry form; the form then offers only the type values of this category. | training, training_material, data_service, software_service, support_and_consulting, community_engagement, coordination_and_policy, other |
| service_activity_metadata | `type` | required | Specific kind of service or activity. Must belong to the chosen category. Each value has a fixed rhythm, one_off, recurring or continuous, set in the value list and not entered (C1). | see value list, e.g. single_training_course, regular_training_course, repository, working_group |
| service_activity_metadata | `description` | required | Short description of what the service or activity is and does. | free text, 1 to 3 sentences |
| service_activity_metadata | `target_audience` | required | Who uses the service or takes part in the activity. | free text |
| service_activity_metadata | `id` | required | Unique identifier of the entry. | short text without spaces |
| service_activity_metadata | `language` | required | Language the entry is written in. | language code, e.g. en, de |
| service_activity_metadata | `license` | optional | Reuse licence of the entry (not of the service or activity). | e.g. CC-BY-4.0 |
| assessment_context | `infrastructure` | optional | Infrastructure or initiative the service or activity belongs to. | free text, e.g. de.NBI, ELIXIR, NFDI consortium |
| assessment_context | `domain` | optional | Research field in which the service or activity is used. | free text |
| assessment_context | `purpose` | optional | Why the impact pathway is made. Several purposes allowed; the first one is the main purpose. | list of: obtain_funding, legitimize_value, improve_operations, increase_visibility |
| assessment_context | `timing` | optional | Whether impact is predicted, monitored or assessed afterwards. | ex_ante, ongoing, ex_post |
| assessment_context | `key_actors` | optional | Who provides the service or carries out the activity, e.g. teams or roles. | list of free text |
| assessment_context | `stakeholders` | optional | Groups interested in the impact of the service or activity. | list of: funders, management, scientific_community, national_authorities, regional_authorities, initiators, hosts, public |
| inputs | `description` | required | A resource that goes into the service or activity; one entry per resource, at least one entry. | free text |
| inputs | `kind` | required | Kind of resource. partnership here means resources contributed by partners (staff, data, money), not the service type partnership. | funding, staff, infrastructure, expertise, partnership, other |
| inputs | `id` | required | Identifier of the input; required like on every pathway entry. | short text |
| inputs | `contributes_to` | optional | Activities this input goes into. | list of activity ids |
| activities | `description` | required | What the team does to provide the service or carry out the activity; at least one entry. | free text |
| activities | `indicators` | optional | Indicators of the scale and nature of the activity. | list of indicator objects |
| activities | `evidence` | optional | Evidence that shows the activity took place and at what scale. | list of evidence objects |
| activities | `id` | required | Identifier that inputs can refer to. | short text |
| activities | `contributes_to` | optional | Outputs this activity produces. | list of output ids |
| outputs | `description` | required | What the activity directly produces; at least one entry. | free text |
| outputs | `output_kinds` | required | List of one or more kinds of output: does the output change people, create digital artifacts or build relationships? Several kinds can apply to one output (C2). | list of at least one: people, artifacts, relationships |
| outputs | `indicators` | optional | Indicators that measure the output. | list of indicator objects |
| outputs | `evidence` | optional | Evidence that shows the output. | list of evidence objects |
| outputs | `id` | required | Identifier that activities can refer to. | short text |
| outputs | `contributes_to` | optional | Outcomes this output contributes to. | list of outcome ids |
| outcomes | `description` | required | What changes for users or partners because of the outputs; at least one entry. | free text |
| outcomes | `change_in` | optional | Where the change shows. | knowledge, behavior, practice, policy, collaboration |
| outcomes | `impact_area` | optional | Which of the nine ELIXIR impact areas the outcome belongs to. Low priority. | nine ELIXIR impact areas |
| outcomes | `indicators` | optional | Indicators that measure the outcome. | list of indicator objects |
| outcomes | `evidence` | optional | Evidence that shows the outcome. | list of evidence objects |
| outcomes | `id` | required | Identifier used for links. | short text |
| outcomes | `contributes_to` | optional | Impacts this outcome contributes to. | list of impact ids |
| impacts | `description` | required | Long-term effect on community, research field or society; at least one entry. | free text |
| impacts | `impact_area` | optional | Which of the nine ELIXIR impact areas the impact belongs to. Low priority. | nine ELIXIR impact areas |
| impacts | `timeframe` | optional | When the effect is expected: short = under 1 year, mid = 1 to 3 years, long = over 3 years. | short, mid, long |
| impacts | `indicators` | optional | Indicators that measure the impact. | list of indicator objects |
| impacts | `evidence` | optional | Evidence that shows the impact. | list of evidence objects |
| impacts | `id` | required | Identifier that outcomes can refer to. | short text |
| indicator (shared) | `id` | required if used | Identifier of the indicator, unique in the file (e.g. ind-1). Evidence points to it with indicator_ref. Required in every indicator that is listed. | short text, no spaces |
| indicator (shared) | `name` | required if used | Name of the indicator: exactly one value with one unit. Required in every indicator that is listed. | free text |
| indicator (shared) | `type` | required if used | Whether the indicator is a number or a qualitative statement. Required in every indicator that is listed. | quantitative, qualitative |
| indicator (shared) | `unit` | optional | Unit of measurement. | free text |
| indicator (shared) | `limitations` | optional | Weaknesses of the indicator itself, e.g. what it does not capture or how hard it is to attribute to the service or activity. | free text |
| indicator (shared) | `catalog_ref` | optional | Reference to an existing indicator catalogue. | free text or link |
| evidence (shared) | `indicator_ref` | optional | The indicator or indicators this evidence supplies data for, by their id. Only indicators of the same entry. Evidence without indicator_ref stands on its own (e.g. on an entry without indicators). | list of indicator ids |
| evidence (shared) | `description` | required if used | What the evidence is and what it shows. | free text |
| evidence (shared) | `type` | optional | Kind of evidence. | narrative, case_study, list_of_examples, testimonial, statistics, survey_result, document |
| evidence (shared) | `link` | optional | Where the evidence can be found. | link |
| evidence (shared) | `data_source` | optional | Where the data comes from. | free text |
| evidence (shared) | `collection_method` | optional | How the data is collected. | existing_data, text_mining, survey, interview, case_study, logs, other |
| evidence (shared) | `availability` | optional | Whether the data already exists or still has to be collected. | exists, to_collect |
| evidence (shared) | `limitations` | optional | Weaknesses or possible biases of the data in this evidence, e.g. self-reporting or a low response rate. | free text |
| evidence (shared) | `effort` | optional | Effort needed to collect the data. | low, medium, high |

## Choices for chat clients

The skill lets people pick from options instead of typing. Every choice is written as a numbered checklist in plain text (works in any client) followed by a fenced block marked `choices` with JSON (`field`, `question`, `multi`, `ordered`, `other`, `options` with `value`, `label`, `hint`, `recommended`). A client such as a web app can render that block as checkboxes or radio buttons and send the picked values back, e.g. as `2, 1` or as the values. See `references/choices.md`.

## Versions

The current schema version is **0.11**. Every pathway file starts with `schema_version: "0.11"` (in quotes, otherwise YAML reads it as a number). Files without the field follow 0.9; lift them with `python3 scripts/migrate.py file.yaml`. See `CHANGELOG.md`.

## Installation

**Claude (web or desktop):** zip this folder (or download the release `.skill` file) and upload it under Settings → Skills, if your organization allows it. Start a new chat afterwards.

**Claude Code:** clone into your skills folder:

```bash
git clone https://github.com/IPK-BIT/impact-pathway-interview ~/.claude/skills/impact-pathway-interview
```

## Using the scripts without Claude

Requires Python 3 with `openpyxl` and `pyyaml`.

```bash
python3 scripts/validate.py pathway.yaml
python3 scripts/convert_template.py filled_template.xlsx out_dir/
python3 scripts/yaml_to_template.py pathway.yaml out.xlsx
python3 scripts/migrate.py old_pathway.yaml
```
