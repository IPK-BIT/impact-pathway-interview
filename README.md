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
