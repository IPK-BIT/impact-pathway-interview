# Impact pathway schema (version 0.11)

Every file starts with `schema_version: "0.11"` (required). Files without it follow the 0.9 rules; lift them with `scripts/migrate.py`.

Each pathway has three blocks: `service_activity_metadata`, `assessment_context` and `pathway` (inputs → activities → outputs → outcomes → impacts). Every entry on every stage has a required `id`; stages link to the next stage with `contributes_to`. Indicators and evidence are optional objects on activities, outputs, outcomes and impacts; inputs have none.

## file (top level)

| field | required | description | values |
|---|---|---|---|
| schema_version | required | Version of the schema rules the file follows. Set automatically by the template conversion and by migrate.py; files without it are treated as 0.9. | fixed value, currently "0.10" |

## service_activity_metadata

| field | required | description | values |
|---|---|---|---|
| title | required | Name of the service or activity; also the title of the pathway. | free text |
| category | required | Broad category of the service or activity. A field of its own, chosen first in the entry form; the form then offers only the type values of this category. | training, training_material, data_service, software_service, support_and_consulting, community_engagement, coordination_and_policy, other |
| type | required | Specific kind of service or activity. Must belong to the chosen category. Each value has a fixed rhythm, one_off, recurring or continuous, set in the value list and not entered (C1). | see value list, e.g. single_training_course, regular_training_course, repository, working_group |
| description | required | Short description of what the service or activity is and does. | free text, 1 to 3 sentences |
| target_audience | required | Who uses the service or takes part in the activity. | free text |
| id | required | Unique identifier of the entry. | short text without spaces |
| language | required | Language the entry is written in. | language code, e.g. en, de |
| license | optional | Reuse licence of the entry (not of the service or activity). | e.g. CC-BY-4.0 |

## assessment_context

| field | required | description | values |
|---|---|---|---|
| infrastructure | optional | Infrastructure or initiative the service or activity belongs to. | free text, e.g. de.NBI, ELIXIR, NFDI consortium |
| domain | optional | Research field in which the service or activity is used. | free text |
| purpose | optional | Why the impact pathway is made. Several purposes allowed; the first one is the main purpose. | list of: obtain_funding, legitimize_value, improve_operations, increase_visibility |
| timing | optional | Whether impact is predicted, monitored or assessed afterwards. | ex_ante, ongoing, ex_post |
| key_actors | optional | Who provides the service or carries out the activity, e.g. teams or roles. | list of free text |
| stakeholders | optional | Groups interested in the impact of the service or activity. | list of: funders, management, scientific_community, national_authorities, regional_authorities, initiators, hosts, public |

## inputs

| field | required | description | values |
|---|---|---|---|
| description | required | A resource that goes into the service or activity; one entry per resource, at least one entry. | free text |
| kind | required | Kind of resource. partnership here means resources contributed by partners (staff, data, money), not the service type partnership. | funding, staff, infrastructure, expertise, partnership, other |
| id | required | Identifier of the input; required like on every pathway entry. | short text |
| contributes_to | optional | Activities this input goes into. | list of activity ids |

## activities

| field | required | description | values |
|---|---|---|---|
| description | required | What the team does to provide the service or carry out the activity; at least one entry. | free text |
| indicators | optional | Indicators of the scale and nature of the activity. | list of indicator objects |
| evidence | optional | Evidence that shows the activity took place and at what scale. | list of evidence objects |
| id | required | Identifier that inputs can refer to. | short text |
| contributes_to | optional | Outputs this activity produces. | list of output ids |

## outputs

| field | required | description | values |
|---|---|---|---|
| description | required | What the activity directly produces; at least one entry. | free text |
| output_kinds | required | List of one or more kinds of output: does the output change people, create digital artifacts or build relationships? Several kinds can apply to one output (C2). | list of at least one: people, artifacts, relationships |
| indicators | optional | Indicators that measure the output. | list of indicator objects |
| evidence | optional | Evidence that shows the output. | list of evidence objects |
| id | required | Identifier that activities can refer to. | short text |
| contributes_to | optional | Outcomes this output contributes to. | list of outcome ids |

## outcomes

| field | required | description | values |
|---|---|---|---|
| description | required | What changes for users or partners because of the outputs; at least one entry. | free text |
| change_in | optional | Where the change shows. | knowledge, behavior, practice, policy, collaboration |
| impact_area | optional | Which of the nine ELIXIR impact areas the outcome belongs to. Low priority. | nine ELIXIR impact areas |
| indicators | optional | Indicators that measure the outcome. | list of indicator objects |
| evidence | optional | Evidence that shows the outcome. | list of evidence objects |
| id | required | Identifier used for links. | short text |
| contributes_to | optional | Impacts this outcome contributes to. | list of impact ids |

## impacts

| field | required | description | values |
|---|---|---|---|
| description | required | Long-term effect on community, research field or society; at least one entry. | free text |
| impact_area | optional | Which of the nine ELIXIR impact areas the impact belongs to. Low priority. | nine ELIXIR impact areas |
| timeframe | optional | When the effect is expected: short = under 1 year, mid = 1 to 3 years, long = over 3 years. | short, mid, long |
| indicators | optional | Indicators that measure the impact. | list of indicator objects |
| evidence | optional | Evidence that shows the impact. | list of evidence objects |
| id | required | Identifier that outcomes can refer to. | short text |

## indicator (shared)

| field | required | description | values |
|---|---|---|---|
| id | required if used | Identifier of the indicator, unique in the file (e.g. ind-1). Evidence points to it with indicator_ref. Required in every indicator that is listed. | short text, no spaces |
| name | required if used | Name of the indicator: exactly one value with one unit. Required in every indicator that is listed. | free text |
| type | required if used | Whether the indicator is a number or a qualitative statement. Required in every indicator that is listed. | quantitative, qualitative |
| unit | optional | Unit of measurement. | free text |
| limitations | optional | Weaknesses of the indicator itself, e.g. what it does not capture or how hard it is to attribute to the service or activity. | free text |
| catalog_ref | optional | Reference to an existing indicator catalogue. | free text or link |

## evidence (shared)

| field | required | description | values |
|---|---|---|---|
| indicator_ref | optional | The indicator or indicators this evidence supplies data for, by their id. Only indicators of the same entry. Evidence without indicator_ref stands on its own (e.g. on an entry without indicators). | list of indicator ids |
| description | required if used | What the evidence is and what it shows. | free text |
| type | optional | Kind of evidence. | narrative, case_study, list_of_examples, testimonial, statistics, survey_result, document |
| link | optional | Where the evidence can be found. | link |
| data_source | optional | Where the data comes from. | free text |
| collection_method | optional | How the data is collected. | existing_data, text_mining, survey, interview, case_study, logs, other |
| availability | optional | Whether the data already exists or still has to be collected. | exists, to_collect |
| limitations | optional | Weaknesses or possible biases of the data in this evidence, e.g. self-reporting or a low response rate. | free text |
| effort | optional | Effort needed to collect the data. | low, medium, high |

## Types per category (fixed rhythm)

Pick the type whose description fits best. When two seem to fit, ask the person and name both descriptions.

| type | category | rhythm | description |
|---|---|---|---|
| single_training_course | training | one_off | A course held once, e.g. a workshop or a one-off summer school. |
| regular_training_course | training | recurring | A course repeated on a schedule, e.g. every semester or twice a year. |
| online_course | training | continuous | A structured course delivered online, with modules and enrolment or support (an activity, not material). |
| training_materials | training_material | continuous | General type for mixed training material, or material that fits none of the more specific material types. |
| teaching_material | training_material | continuous | Material trainers use to run a course: slides with speaker notes, scripts, worksheets, exercises. |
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
