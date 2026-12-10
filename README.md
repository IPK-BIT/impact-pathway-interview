# impact-pathway-interview

A Claude skill that interviews people about the impact of research data services and activities (repositories, trainings, tools, helpdesks, community work) and builds impact pathways from inputs to impacts, with indicators and evidence.

Developed in the project "Developing Reusable Impact Pathways for Research Data Services and Activities" at the 5th BioHackathon Germany (de.NBI, Göttingen, December 2026).

## What it does

- **Flow A, from impact to service:** someone wants a certain impact and gets suggestions for services and activities that could achieve it.
- **Flow B, from service to impact:** someone has a service or activity and is guided through describing its pathway (inputs → activities → outputs → outcomes → impacts) and choosing indicators and evidence.
- **Template check:** a filled Excel template is converted to YAML and checked against the schema.

## The schema at a glance

```mermaid
flowchart TB
    subgraph file["Impact pathway (one file per service or activity)"]
        direction LR
        meta["<span style='font-size:20px'><b>service_activity_metadata</b></span><br/><b>title</b><br/><b>category</b><br/><b>type</b><br/><b>description</b><br/><b>target_audience</b><br/><b>language</b><br/>license"]
        ctx["<span style='font-size:20px'><b>assessment_context</b></span><br/>infrastructure<br/>domain<br/>purpose<br/>timing<br/>key_actors<br/>stakeholders"]
    end

    subgraph pathway["pathway: at least one entry per stage"]
        direction LR
        IN["<span style='font-size:20px'><b>Inputs</b></span><br/><b>description</b><br/><b>kind</b>"] --> ACT["<span style='font-size:20px'><b>Activities</b></span><br/><b>description</b><br/>indicators<br/>evidence"]
        ACT --> OUT["<span style='font-size:20px'><b>Outputs</b></span><br/><b>description</b><br/><b>output_kinds</b><br/>indicators<br/>evidence"]
        OUT --> OC["<span style='font-size:20px'><b>Outcomes</b></span><br/><b>description</b><br/>change_in<br/>impact_area<br/>indicators<br/>evidence"]
        OC --> IM["<span style='font-size:20px'><b>Impacts</b></span><br/><b>description</b><br/>impact_area<br/>timeframe<br/>indicators<br/>evidence"]
    end

    subgraph measure["optional on activities, outputs, outcomes and impacts"]
        direction LR
        EV["<span style='font-size:20px'><b>Evidence</b></span><br/><b>description</b><br/>type<br/>link<br/>indicator_ref<br/>data_source<br/>collection_method<br/>availability<br/>effort<br/>limitations"] -- indicator_ref --> IND["<span style='font-size:20px'><b>Indicator</b></span><br/><b>name</b><br/><b>type</b><br/>unit<br/>limitations<br/>catalog_ref"]
    end

    file ~~~ pathway
    pathway -.-> measure

    classDef stage fill:#0B6E6D,stroke:#0B6E6D,color:#F6F5EF
    classDef block fill:#E4E6E1,stroke:#5C686D,color:#1F2D33
    classDef obj fill:#F6F5EF,stroke:#A85E1A,color:#1F2D33
    class IN,ACT,OUT,OC,IM stage
    class meta,ctx block
    class IND,EV obj
```

Required fields are in **bold**; in Evidence and Indicator they are required once such an object is listed. Not shown: every entry and every indicator has an `id`, and each stage points to the next with `contributes_to`. All fields are listed in the table under *Schema fields* below.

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

The same table as on the project page. 58 fields. Fields in **bold** are required: 20 always, and 4 in the shared objects (indicator, evidence) once such an object is listed. All other fields are optional. Value lists with a description per value are in `references/schema.md`; the machine-readable form is `references/schema.json`.

| Block | Field | Description | Allowed values |
|---|---|---|---|
| file (top level) | **`schema_version`** | Version of the schema rules the file follows. Set automatically by the template conversion and by migrate.py; files without it are treated as 0.9. | fixed value, currently "0.11" |
| service_activity_metadata | **`title`** | Name of the service or activity. This is also used as the title of the impact pathway. | free text |
| service_activity_metadata | **`category`** | Broad category of the service or activity. A field of its own, chosen first in the entry form; the form then offers only the type values of this category. | list of: training, training_material, data_service, software_service, support_and_consulting, community_engagement, coordination_and_policy, other |
| service_activity_metadata | **`type`** | Specific type of service or activity within the selected category. Each type has a predefined rhythm (one_off, recurring, or continuous), specified in the value list. | see value list, e.g. single_training_course, regular_training_course, repository, working_group |
| service_activity_metadata | **`description`** | Short description of what the service or activity provides or does. | free text, 1 to 3 sentences |
| service_activity_metadata | **`target_audience`** | Who uses the service or takes part in the activity. | free text |
| service_activity_metadata | **`id`** | Unique identifier of the entry. | short text without spaces |
| service_activity_metadata | **`language`** | Language the entry is written in. | language code, e.g. en, de |
| service_activity_metadata | `license` | Reuse licence of the entry (not of the service or activity itself). | free text, with URL if available, e.g. CC0 1.0 https://creativecommons.org/publicdomain/zero/1.0/deed.de |
| assessment_context | `infrastructure` | Infrastructure or initiative the service or activity belongs to. | free text, e.g. de.NBI, ELIXIR, NFDI consortium |
| assessment_context | `domain` | Research field in which the service or activity is used. | free text |
| assessment_context | `purpose` | The reason(s) for developing the impact pathway. If several purposes are listed, the first is the main purpose. | list of: obtain_funding, legitimize_value, improve_operations, increase_visibility |
| assessment_context | `timing` | Whether the impact is considered: anticipated before implementation (ex_ante), monitored as it develops (ongoing), or assessed after it has occurred (ex_post). | ex_ante, ongoing, ex_post |
| assessment_context | `key_actors` | Who provides the service or carries out the activity, e.g. teams or roles. | list of free text |
| assessment_context | `stakeholders` | Groups that have an interest in, or may be affected by, the impact of the service or activity. | list of: funders, management, scientific_community, national_authorities, regional_authorities, initiators, hosts, public |
| inputs | **`description`** | Resources used to provide the service or carry out the activity. Create one entry per resource and include at least one resource. | free text |
| inputs | **`kind`** | Kind of resource. Partnership here means resources contributed by partners (staff, data, money), not the service type partnership. | list of: funding, staff, infrastructure, expertise, partnership, other |
| inputs | **`id`** | Identifier of the input. | short text, no spaces (e.g. IN-1) |
| inputs | `contributes_to` | Activity or activities that use this input. | list of activity IDs |
| activities | **`description`** | What is done to provide the service or carry out the activity; the bridge between inputs and outputs; at least one entry. | free text |
| activities | `indicators` | Indicators of the scale and nature of the activity. | list of indicator objects |
| activities | `evidence` | Evidence that shows the activity took place and at what scale. | list of evidence objects |
| activities | **`id`** | Identifier of the activity that inputs can refer to. | short text, no spaces (e.g. ACT-1) |
| activities | `contributes_to` | Outputs this activity produces. | list of output IDs |
| outputs | **`description`** | What the activity/activities directly produce/s; at least one entry. | free text |
| outputs | **`output_kinds`** | List of one or more kinds of output: does the output change people, create digital artifacts or build relationships? Several kinds can apply to one output. | list of at least one: people, artifacts, relationships |
| outputs | `indicators` | Indicators that measure the output. | list of indicator objects |
| outputs | `evidence` | Evidence that shows the output. | list of evidence objects |
| outputs | **`id`** | Identifier of the output that activities can refer to. | short text, no spaces (e.g. OUT-1) |
| outputs | `contributes_to` | Outcomes to which this output contributes. | list of outcome IDs |
| outcomes | **`description`** | What changes for users or partners because of the outputs; at least one entry. | free text |
| outcomes | `change_in` | Where the change shows. | list of: knowledge, behavior, practice, policy, collaboration |
| outcomes | `impact_area` | Which of the nine ELIXIR impact areas (https://doi.org/10.7490/f1000research.1119614.1) the outcome belongs to. Low priority. | list of: research_efficiency, bioinformatics_resource_uptake, scientific_legacy, infrastructure_sustainability, relationship_capital, policy_influence, human_capital, public_awareness, equal_opportunity |
| outcomes | `indicators` | Indicators that measure the outcome. | list of indicator objects |
| outcomes | `evidence` | Evidence that shows the outcome. | list of evidence objects |
| outcomes | **`id`** | Identifier of the outcome that impacts can refer to. | short text, no spaces (e.g. OC-1) |
| outcomes | `contributes_to` | Impacts this outcome contributes to. | list of impact IDs |
| impacts | **`description`** | Long-term effect on community, research field or society; at least one entry. | free text |
| impacts | `impact_area` | Which of the nine ELIXIR impact areas (https://doi.org/10.7490/f1000research.1119614.1) the impact belongs to. Low priority. | list of: research_efficiency, bioinformatics_resource_uptake, scientific_legacy, infrastructure_sustainability, relationship_capital, policy_influence, human_capital, public_awareness, equal_opportunity |
| impacts | `timeframe` | When the effect is expected: short = under 1 year, mid = 1 to 3 years, long = over 3 years. | short, mid, long |
| impacts | `indicators` | Indicators that measure the impact. | list of indicator objects |
| impacts | `evidence` | Evidence that shows the impact. | list of evidence objects |
| impacts | **`id`** | Identifier of the impact. | short text, no spaces (e.g. IM-1) |
| indicator (shared) | **`id`** | A unique ID for this indicator in this path. Evidence uses this ID in `indicator_ref` to show which indicator it relates to. | short text, no spaces (e.g. OUT-1_ind-1) |
| indicator (shared) | **`name`** | Name of the indicator: exactly one value with one unit. Required in every indicator that is listed. | free text |
| indicator (shared) | **`type`** | Whether the indicator is a number or a qualitative statement. Required in every indicator that is listed. | quantitative, qualitative |
| indicator (shared) | `unit` | Unit used to express a quantitative indicator. | free text |
| indicator (shared) | `limitations` | Limitations of the indicator itself, such as what it does not capture or how difficult it is to attribute a change to the service or activity. | free text |
| indicator (shared) | `catalog_ref` | Reference to an existing indicator catalogue. | free text or link |
| evidence (shared) | `indicator_ref` | The indicator or indicators this evidence supplies data for, based on their ID. Only indicators of the same entry. Evidence without indicator_ref is independent and not linked to a specific indicator (e.g. on an entry without indicators). | list of indicator IDs |
| evidence (shared) | **`description`** | What the evidence is and what it shows. | free text |
| evidence (shared) | `type` | Kind of evidence. Category that best describes the evidence. | list of: narrative, case_study, list_of_examples, testimonial, statistics, survey_result, document |
| evidence (shared) | `link` | Link to where the evidence can be accessed. | link |
| evidence (shared) | `data_source` | Source from which the evidence data comes. | free text |
| evidence (shared) | `collection_method` | How the data is collected. | list of: existing_data, text_mining, survey, interview, case_study, logs, other |
| evidence (shared) | `availability` | Whether the data already exists or still has to be collected. | list of: exists, to_collect |
| evidence (shared) | `limitations` | Limitations or possible biases in the evidence data, such as self-reporting or a low response rate. | free text |
| evidence (shared) | `effort` | Effort needed to collect the data. | list of: low, medium, high |

## Choices for chat clients

The skill lets people pick from options instead of typing. Every choice is written as a numbered checklist in plain text (works in any client) followed by a fenced block marked `choices` with JSON (`field`, `question`, `multi`, `ordered`, `other`, `options` with `value`, `label`, `hint`, `recommended`). A client such as a web app can render that block as checkboxes or radio buttons and send the picked values back, e.g. as `2, 1` or as the values. See `references/choices.md`.

## Versions

The current schema version is **0.11**. Every pathway file starts with `schema_version: "0.11"` (in quotes, otherwise YAML reads it as a number). Files without the field follow 0.9; lift them with `python3 scripts/migrate.py file.yaml`. See `CHANGELOG.md`.

## Sources

Material the schema and the skill draw on. Add further sources here as a list entry: authors, year, title, kind, link.

- De Ruyck K, Melo AMP, Stansberg C, et al. (2023). *ELIXIR's Impact Toolkit* [version 1; not peer reviewed]. F1000Research 12(ELIXIR):1127 (document). https://doi.org/10.7490/f1000research.1119614.1
- Griniece E, Angelis J, Reid A, Vignetti S, Catalano J, Helman A, Barberis Rami M, Kroll H (RI-PATHS consortium). *Guidebook for Socio-Economic Impact Assessment of Research Infrastructures*. https://ri-paths-tool.eu/files/RI-PATHS_Guidebook.pdf (also https://doi.org/10.5281/zenodo.3950043)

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
