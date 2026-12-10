# Offering choices

People should pick more and type less. Whenever an answer can be chosen from a set, offer the set.
This works the same with every model and every chat surface: the choice is written as plain text
that any client can show, plus a machine-readable block that a client (such as a web app) can turn
into buttons or checkboxes.

## When to offer a choice

- **Always** for fields with a fixed value list: `category`, `type` (only the types of the chosen
  category), `purpose`, `timing`, `stakeholders`, `inputs.kind`, `output_kinds`, `change_in`,
  `impact_area`, `timeframe`, indicator `type`, evidence `type`, `collection_method`, `availability`,
  `effort`. Take the values from `references/schema.json` (`lists`) and their one-line descriptions from `value_descriptions` (for `type`: `types[...].description`).
- **As suggestions** for free-text fields where you can propose good candidates: activities, outputs,
  outcomes, impacts, indicators, evidence and data sources. Draft 2 to 6 concrete options from the
  person's earlier answers and from similar examples in `references/examples/`, and name the example
  an option comes from.
- **For confirmations**: "Is this right?" with options such as *Yes*, *Change something*.
- **Not** for open questions where suggestions would put words in the person's mouth, such as the
  first description of their service or activity, or a figure only they can know. Ask those openly.

## How to write a choice

Start with one or two plain sentences on what the field means (from `references/schema.md`), then the question, then the options as a numbered checklist with their descriptions, then the block. Example:

```
Why is this pathway being made? This decides what the pathway should show, for example the value for a funder or ideas to improve the service.
Which purposes does this pathway serve? Choose one or more; the first one you choose counts as the main purpose.

- [ ] 1. improve_operations – improve how the service or activity is run
- [ ] 2. legitimize_value – show funders or management the value
- [ ] 3. increase_visibility – make the service or activity better known
- [ ] 4. obtain_funding – support a funding application
- [ ] 5. Something else (please describe)

Reply with the numbers, e.g. "2, 1".
```

````
```choices
{"field": "assessment_context.purpose", "question": "Which purposes does this pathway serve?",
 "multi": true, "ordered": true, "other": true,
 "options": [
  {"value": "improve_operations", "label": "improve_operations", "hint": "improve how the service or activity is run"},
  {"value": "legitimize_value", "label": "legitimize_value", "hint": "show funders or management the value"},
  {"value": "increase_visibility", "label": "increase_visibility", "hint": "make the service or activity better known"},
  {"value": "obtain_funding", "label": "obtain_funding", "hint": "support a funding application"}
 ]}
```
````

Rules for the block:

- `field`: the schema path the answer goes to (e.g. `service_activity_metadata.type`,
  `pathway.outputs.description`, `indicator.name`). Use `null` for confirmations.
- `multi`: `true` for list fields (`purpose`, `stakeholders`, `output_kinds`) and for picking several
  suggestions (e.g. indicators); `false` for single values (`category`, `type`, `timing`, ...).
- `ordered`: `true` only where the order matters (`purpose`: the first is the main purpose).
- `other`: `true` when the person may give their own answer instead of or besides the options.
  Never for fixed value lists that do not allow other values; there, leave it out.
- `options`: `value` is what goes into the pathway, `label` what the person sees, `hint` one short
  line (the description from the schema, or which example a suggestion comes from).
- Mark a recommended option with `"recommended": true` and put it first, when you have a reason.
- Keep the plain-text list and the block identical in content and order. A client that shows the
  block hides the plain-text list or not; both must work on their own.

## Reading the answer

- Accept numbers ("1, 3"), values ("legitimize_value"), labels, or a client's selection.
- "all" and "none" mean what they say. Free text next to the numbers is the *other* answer.
- Repeat back in one line what you understood before moving on, e.g. "Purpose: legitimize_value
  (main), improve_operations."
- For suggestions the person picked, ask only what is still missing (e.g. the unit of a chosen
  indicator), again with options where possible.

## Order of questions with choices

Ask one choice at a time. Do not stack several choice blocks in one message, except two that belong
together and are short (e.g. `availability` and `effort` of the same evidence).
