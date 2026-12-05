# A US state profile of CPSV-AP (draft)

CPSV-AP, the European Commission's Core Public Service Vocabulary Application Profile, is a shared way
to describe a public service: who's responsible, what's needed, what it costs, how to use it and the
law behind it. Countries adapt it to their own system: Flanders, Estonia and Italy have each built on
it. This page sets out how a US state would, and where each part goes in an AI Service Charter.

It's a draft for discussion, written by dotmind. Nothing here is adopted by any state.

## What stays the same

The core of CPSV-AP works for US states as it is. A charter's `service` section already carries it, and
[Common Agent Roles](https://github.com/dotmind-org/common-agent-roles) exports it as CPSV-AP linked data
that passes the European checks (SHACL shapes for CPSV-AP 3.2.0).

| CPSV-AP | Charter field |
| --- | --- |
| Competent authority | `service.competent_authority` |
| Requirement, and the evidence that meets it | `service.requirements[].evidence` |
| Rule | `rules`, linked to a requirement with `requirement` |
| Output | `service.outputs` |
| Cost | `service.costs` |
| Channel | `service.channels` |
| Legal resource | `service.legal_sources`, pointing to entries in `sources` |
| Life event, business event | `service.life_events`, `service.business_events` |
| Processing time | `service.processing_time` |

## What a US state adds

| Need | Why | Where it goes today | Proposed |
| --- | --- | --- | --- |
| **Who sets the rules, as well as who runs it** | Many services are run by a state under federal rules (SNAP, unemployment insurance), or by counties under state rules. | Name both in `competent_authority`, or describe it in the source summary. | A field for the rule-setting authority, separate from the one that delivers the service. |
| **Eligibility** | In the US the hard part is usually who qualifies: income limits, household size, residency, age. | `service.requirements` with their evidence, and `rules` that say how each is checked. A person always decides. | Structured criteria (such as an income limit by household size) that a screener can read. |
| **State law** | Residents and staff need the section of the code that governs the service. | A `sources` entry for the law, listed in `service.legal_sources`. | Nothing more: this works today. |
| **Languages** | State language access rules say which languages services and forms are offered in. | Approved messages in each language, and `signoff.translations`. | A list of the languages the service itself is offered in. |
| **Where to get help** | 211, navigators and community organizations help people use services. | A channel of type `assisted`, or `phone`. | Nothing more: this works today. |
| **Readiness for AI agents** | Whether a description is good enough for an agent to answer from, and who signed it off. | The charter itself: `signoff.owner`, `illustrative`, sources and approved messages. | Nothing more: that's what a charter is for. |

Where something is "proposed", it would go to Common Agent Roles as a change to the standard, with the
reasons, before any charter here uses it.

## Blueprints

[`blueprints/`](../blueprints/) has state-neutral charters for services every state runs. Each fills in
what states share (what's needed, the decisions only a person makes, the safeguards) and leaves what
differs as `[BRACKETED]` placeholders, listed under `x-blueprint.fill_in`.

## Sources

- European Commission, SEMIC, [CPSV-AP 3.2.0](https://semiceu.github.io/CPSV-AP/releases/3.2.0).
- [Common Agent Roles](https://github.com/dotmind-org/common-agent-roles), the standard the charters follow.
