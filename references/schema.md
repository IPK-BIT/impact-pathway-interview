# Impact pathway schema (version 0.11)

Every file starts with `schema_version: "0.11"` (required). Files without it follow the 0.9 rules; lift them with `scripts/migrate.py`.

Each pathway has three blocks: `service_activity_metadata`, `assessment_context` and `pathway` (inputs → activities → outputs → outcomes → impacts). Every entry on every stage has a required `id`; stages link to the next stage with `contributes_to`. Indicators and evidence are optional objects on activities, outputs, outcomes and impacts; inputs have none.

## file (top level)

| field | required | description | values |
|---|---|---|---|
| schema_version | required | Version of the schema rules the file follows. Set automatically by the template conversion and by migrate.py; files without it are treated as 0.9. | fixed value, currently "0.11" |

## service_activity_metadata

| field | required | description | values |
|---|---|---|---|
| title | required | Name of the service or activity. This is also used as the title of the impact pathway. | free text |
| category | required | Broad category of the service or activity. A field of its own, chosen first in the entry form; the form then offers only the type values of this category. | list of: training, training_material, data_service, software_service, support_and_consulting, community_engagement, coordination_and_policy, other |
| type | required | Specific type of service or activity within the selected category. Each type has a predefined rhythm (one_off, recurring, or continuous), specified in the value list. | see value list, e.g. single_training_course, regular_training_course, repository, working_group |
| description | required | Short description of what the service or activity provides or does. | free text, 1 to 3 sentences |
| target_audience | required | Who uses the service or takes part in the activity. | free text |
| id | required | Unique identifier of the entry. | short text without spaces |
| language | required | Language the entry is written in. | language code, e.g. en, de |
| license | optional | Reuse licence of the entry (not of the service or activity itself). | free text, with URL if available, e.g. CC0 1.0 https://creativecommons.org/publicdomain/zero/1.0/deed.de |

## assessment_context

| field | required | description | values |
|---|---|---|---|
| infrastructure | optional | Infrastructure or initiative the service or activity belongs to. | free text, e.g. de.NBI, ELIXIR, NFDI consortium |
| domain | optional | Research field in which the service or activity is used. | free text |
| purpose | optional | The reason(s) for developing the impact pathway. If several purposes are listed, the first is the main purpose. | list of: obtain_funding, legitimize_value, improve_operations, increase_visibility |
| timing | optional | Whether the impact is considered: anticipated before implementation (ex_ante), monitored as it develops (ongoing), or assessed after it has occurred (ex_post). | ex_ante, ongoing, ex_post |
| key_actors | optional | Who provides the service or carries out the activity, e.g. teams or roles. | list of free text |
| stakeholders | optional | Groups that have an interest in, or may be affected by, the impact of the service or activity. | list of: funders, management, scientific_community, national_authorities, regional_authorities, initiators, hosts, public |

## inputs

| field | required | description | values |
|---|---|---|---|
| description | required | Resources used to provide the service or carry out the activity. Create one entry per resource and include at least one resource. | free text |
| kind | required | Kind of resource. Partnership here means resources contributed by partners (staff, data, money), not the service type partnership. | list of: funding, staff, infrastructure, expertise, partnership, other |
| id | required | Identifier of the input. | short text, no spaces (e.g. IN-1) |
| contributes_to | optional | Activity or activities that use this input. | list of activity IDs |

## activities

| field | required | description | values |
|---|---|---|---|
| description | required | What is done to provide the service or carry out the activity; the bridge between inputs and outputs; at least one entry. | free text |
| indicators | optional | Indicators of the scale and nature of the activity. | list of indicator objects |
| evidence | optional | Evidence that shows the activity took place and at what scale. | list of evidence objects |
| id | required | Identifier of the activity that inputs can refer to. | short text, no spaces (e.g. ACT-1) |
| contributes_to | optional | Outputs this activity produces. | list of output IDs |

## outputs

| field | required | description | values |
|---|---|---|---|
| description | required | What the activity/activities directly produce/s; at least one entry. | free text |
| output_kinds | required | List of one or more kinds of output: does the output change people, create digital artifacts or build relationships? Several kinds can apply to one output. | list of at least one: people, artifacts, relationships |
| indicators | optional | Indicators that measure the output. | list of indicator objects |
| evidence | optional | Evidence that shows the output. | list of evidence objects |
| id | required | Identifier of the output that activities can refer to. | short text, no spaces (e.g. OUT-1) |
| contributes_to | optional | Outcomes to which this output contributes. | list of outcome IDs |

## outcomes

| field | required | description | values |
|---|---|---|---|
| description | required | What changes for users or partners because of the outputs; at least one entry. | free text |
| change_in | optional | Where the change shows. | list of: knowledge, behavior, practice, policy, collaboration |
| impact_area | optional | Which of the nine ELIXIR impact areas (https://doi.org/10.7490/f1000research.1119614.1) the outcome belongs to. Low priority. | list of: research_efficiency, bioinformatics_resource_uptake, scientific_legacy, infrastructure_sustainability, relationship_capital, policy_influence, human_capital, public_awareness, equal_opportunity |
| indicators | optional | Indicators that measure the outcome. | list of indicator objects |
| evidence | optional | Evidence that shows the outcome. | list of evidence objects |
| id | required | Identifier of the outcome that impacts can refer to. | short text, no spaces (e.g. OC-1) |
| contributes_to | optional | Impacts this outcome contributes to. | list of impact IDs |

## impacts

| field | required | description | values |
|---|---|---|---|
| description | required | Long-term effect on community, research field or society; at least one entry. | free text |
| impact_area | optional | Which of the nine ELIXIR impact areas (https://doi.org/10.7490/f1000research.1119614.1) the impact belongs to. Low priority. | list of: research_efficiency, bioinformatics_resource_uptake, scientific_legacy, infrastructure_sustainability, relationship_capital, policy_influence, human_capital, public_awareness, equal_opportunity |
| timeframe | optional | When the effect is expected: short = under 1 year, mid = 1 to 3 years, long = over 3 years. | short, mid, long |
| indicators | optional | Indicators that measure the impact. | list of indicator objects |
| evidence | optional | Evidence that shows the impact. | list of evidence objects |
| id | required | Identifier of the impact. | short text, no spaces (e.g. IM-1) |

## indicator (shared)

| field | required | description | values |
|---|---|---|---|
| id | required if used | A unique ID for this indicator in this path. Evidence uses this ID in `indicator_ref` to show which indicator it relates to. | short text, no spaces (e.g. OUT-1_ind-1) |
| name | required if used | Name of the indicator: exactly one value with one unit. Required in every indicator that is listed. | free text |
| type | required if used | Whether the indicator is a number or a qualitative statement. Required in every indicator that is listed. | quantitative, qualitative |
| unit | optional | Unit used to express a quantitative indicator. | free text |
| limitations | optional | Limitations of the indicator itself, such as what it does not capture or how difficult it is to attribute a change to the service or activity. | free text |
| catalog_ref | optional | Reference to an existing indicator catalogue. | free text or link |

## evidence (shared)

| field | required | description | values |
|---|---|---|---|
| indicator_ref | optional | The indicator or indicators this evidence supplies data for, based on their ID. Only indicators of the same entry. Evidence without indicator_ref is independent and not linked to a specific indicator (e.g. on an entry without indicators). | list of indicator IDs |
| description | required if used | What the evidence is and what it shows. | free text |
| type | optional | Kind of evidence. Category that best describes the evidence. | list of: narrative, case_study, list_of_examples, testimonial, statistics, survey_result, document |
| link | optional | Link to where the evidence can be accessed. | link |
| data_source | optional | Source from which the evidence data comes. | free text |
| collection_method | optional | How the data is collected. | list of: existing_data, text_mining, survey, interview, case_study, logs, other |
| availability | optional | Whether the data already exists or still has to be collected. | list of: exists, to_collect |
| limitations | optional | Limitations or possible biases in the evidence data, such as self-reporting or a low response rate. | free text |
| effort | optional | Effort needed to collect the data. | list of: low, medium, high |

## Types per category (fixed rhythm)

Pick the type whose description fits best. When two seem to fit, ask the person and name both descriptions.

| type | category | rhythm | description |
|---|---|---|---|
| single_training_course | training | one_off | A course held once, e.g. a workshop or a one-off summer school. |
| regular_training_course | training | recurring | A course repeated on a schedule, e.g. every semester or twice a year. |
| online_course | training | continuous | A structured course delivered online for self-paced learning, with modules and enrolment or support (an activity, not material). |
| training_materials | training_material | continuous | A general category for mixed teaching materials or materials that do not fit into any of the more specific categories. |
| teaching_material | training_material | continuous | Material trainers use to run a course: e.g. slides with speaker notes, scripts, worksheets, exercises. |
| self_learning_material | training_material | continuous | Material learners work through alone, without a course around it: tutorials, screencasts, guides. |
| didactic_material | training_material | continuous | Concepts for teaching rather than content: learning objectives, lesson plans, modular course frameworks. |
| repository | data_service | continuous | A service that stores and publishes research data, usually with persistent identifiers. |
| database | data_service | continuous | A curated collection of data that users query or browse, e.g. a knowledge base or reference database. |
| data_curation | data_service | continuous | Checking, cleaning, annotating or enriching data, as a service or recurring task. |
| software_tool | software_service | continuous | Software users install or run themselves, e.g. a library, desktop tool or command-line tool. |
| web_service | software_service | continuous | Software offered online for users to work with, e.g. a portal, web application or API. |
| workflow_platform | software_service | continuous | A platform for building and running analysis workflows, e.g. Galaxy or a workflow system. |
| compute_infrastructure | software_service | continuous | Computing or storage capacity offered to users, e.g. a cluster or cloud. |
| helpdesk | support_and_consulting | continuous | Answering user questions and support requests, e.g. by ticket, chat or email. |
| rdm_consulting | support_and_consulting | continuous | Advice on research data management for projects or groups, e.g. help with data management plans. |
| working_group | community_engagement | recurring | A group that meets regularly to work on a shared topic, e.g. a standards group. |
| community_event | community_engagement | one_off | An event held once for a community, e.g. a conference, hackathon or meetup. |
| network | community_engagement | continuous | An open, lasting network of many people or institutions that exchange and cooperate without a formal agreement between all members. |
| partnership | community_engagement | continuous | A formal, lasting cooperation between a few named institutions or initiatives, usually based on an agreement. Not the same as the input kind partnership. |
| coordination | coordination_and_policy | continuous | Organising and steering work across groups or institutions, e.g. a coordination office. |
| policy_engagement | coordination_and_policy | continuous | Developing, adopting or influencing policies, e.g. a research data policy. |
| project | coordination_and_policy | one_off | A time-limited project with its own goals, funding and end date. |
| other | other | not fixed | Anything that fits none of the types above; describe it in the description field. |

## Value lists

Each value with a one-line description, to explain the options when you offer a choice.

### category

- `training`: Courses and other teaching events
- `training_material`: Material for teaching or self-study
- `data_service`: Services that store, curate or provide data
- `software_service`: Software, web services, platforms and compute
- `support_and_consulting`: Helpdesks and advice on research data management
- `community_engagement`: Groups, events, networks and partnerships of a community
- `coordination_and_policy`: Coordination, projects and work on policies
- `other`: Fits none of the categories above

### input_kind

- `funding`: Money, e.g. a grant or budget
- `staff`: Working time of people
- `infrastructure`: Servers, rooms, software, equipment
- `expertise`: Know-how that people bring in
- `partnership`: Resources contributed by partners (staff, data, money)
- `other`: Any other resource

### change_in

- `knowledge`: People know or understand something new
- `behavior`: People act differently in a single situation
- `practice`: People work differently on a regular basis
- `policy`: Rules, guidelines or standards change
- `collaboration`: People or institutions work together (more)

### impact_area

- `research_efficiency`: Research becomes faster or cheaper
- `bioinformatics_resource_uptake`: Bioinformatics resources are used more
- `scientific_legacy`: Data and results stay available and reusable
- `infrastructure_sustainability`: Infrastructures last and are better integrated
- `relationship_capital`: Stronger networks and trust between people and institutions
- `policy_influence`: Policies and funder requirements are shaped
- `human_capital`: People gain skills and careers
- `public_awareness`: The public knows more about the topic
- `equal_opportunity`: Fairer access and participation

### timeframe

- `short`: Expected within 1 year
- `mid`: Expected in 1 to 3 years
- `long`: Expected after more than 3 years

### purpose

- `obtain_funding`: Support a funding application
- `legitimize_value`: Show funders or management the value
- `improve_operations`: Improve how the service or activity is run
- `increase_visibility`: Make the service or activity better known

### timing

- `ex_ante`: Before the service or activity starts (planning)
- `ongoing`: While it is running
- `ex_post`: After it has ended or a phase is complete

### stakeholders

- `funders`: Those who pay for it
- `management`: Leadership of the institution or infrastructure
- `scientific_community`: Researchers in the field
- `national_authorities`: Ministries and national agencies
- `regional_authorities`: State or regional government
- `initiators`: Those who started the service or activity
- `hosts`: The institution that runs or houses it
- `public`: The general public

### indicator_type

- `quantitative`: A number (count, share, amount)
- `qualitative`: A description, statement or example

### collection_method

- `existing_data`: Data that is already there (records, lists, databases)
- `text_mining`: Searching texts, e.g. publications for citations
- `survey`: Questionnaire
- `interview`: Talking to people
- `case_study`: In-depth look at single cases
- `logs`: Automatic logs or usage statistics
- `other`: Any other method

### availability

- `exists`: The data is already collected
- `to_collect`: The data still has to be collected

### effort

- `low`: A few hours
- `medium`: A few days
- `high`: Weeks or ongoing work

### evidence_type

- `narrative`: A written account
- `case_study`: An in-depth description of single cases
- `list_of_examples`: A list of concrete examples
- `testimonial`: Statements or quotes of people
- `statistics`: Numbers from records or logs
- `survey_result`: Results of a survey
- `document`: A document such as a report, policy or minutes

### output_kinds

- `people`: People trained, informed or supported
- `artifacts`: Things produced: data, software, documents, materials
- `relationships`: Contacts, collaborations, networks formed
