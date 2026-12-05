# A US state profile of CPSV-AP (draft)

CPSV-AP, the European Commission's Core Public Service Vocabulary Application Profile, is a shared way
to describe a public service: who's responsible, what's needed, what it costs, how to use it and the
law behind it. Countries adapt it to their own system: Flanders, Estonia and Italy have each built on
it. This page sets out how a US state would, and where each part goes in an AI Service Charter.

It's a draft for discussion, written by dotmind. Nothing here is adopted by any state.

**The rule: nothing invented.** Every code a charter uses comes from a published list, and every fact
from a source someone can check. Where CPSV-AP recommends a European vocabulary and nothing American
replaces it, we use the European one. Where the US already has a standard or a register, we use that.
Where no source gives a fact, the field stays empty.

## The crosswalk

How one service is described in each format, and where the value comes from.

| What | Charter field (Common Agent Roles 0.6) | CPSV-AP 3.2 | Open Referral HSDS 3.0 | schema.org | Source of the value |
| --- | --- | --- | --- | --- | --- |
| The service | `id`, `name`, `description` | Public Service | service | GovernmentService | The agency |
| Who runs it | `service.competent_authority` | has competent authority | organization | provider | The agency |
| The federal program behind it | `service.assistance_listings` | is classified by | funding | identifier | [Assistance Listings](https://sam.gov/content/assistance-listings) on SAM.gov, as shown on the [Federal Program Inventory](https://fpi.omb.gov/) |
| Where it applies | `service.area`, `service.area_codes` | spatial | service_areas | areaServed | [Census geographic codes](https://www2.census.gov/geo/docs/reference/codes2020/) (GEOID) |
| Whether it's running | `service.status` | | status | | The agency (HSDS's values) |
| Languages it's offered in | `service.languages` | language | languages | availableLanguage | The agency; BCP 47 tags, exported to CPSV-AP with the [EU Language authority table](http://publications.europa.eu/resource/authority/language) |
| What's needed, and the proof | `service.requirements`, their `evidence` (with the form's `url`) | holds requirement, has supporting evidence | eligibility_description, required_documents | | The agency |
| What it produces | `service.outputs` | produces | | produces | The agency |
| What it costs | `service.costs` | has cost | cost_options, fees_description | offers | The agency |
| How to use it | `service.channels` (with `url`, `phones`, `email`, `address`) | has channel | application_process, phones, service_at_locations | availableChannel | The agency; channel types exported with the [Europass channel type table](http://data.europa.eu/snb/com-channel/25831c2) CPSV-AP recommends |
| How to reach a person | `service.contact_points` | contact point | contacts, phones, schedules | availableChannel | The agency |
| How long it takes | `service.processing_time` | processing time | wait_time | processingTime | The agency |
| The law | `service.legal_sources` | has legal resource | | | The state code or regulation |
| Life events | `service.life_events` | is grouped by (Life Event) | | | The [EU Life Events vocabulary](http://data.europa.eu/ox8/life-event/LE) CPSV-AP recommends; a state's own labels are kept as labels |
| Business events | `service.business_events` | is grouped by (Business Event) | | | The [EU Business Events vocabulary](http://data.europa.eu/m58/business-event/BE) |
| Federal life experiences | `service.federal_life_experiences` | is grouped by (Life Event) | | | [performance.gov](https://www.performance.gov/cx/projects/) (OMB Circular A-11 Section 280) |

The code lists are in [`codelists/`](../codelists/), each with its source and the date it was read.
`tools/export_cpsv_ap.py`, `tools/export_hsds.py` and `tools/export_schema_org.py` write the three
formats. In this repository every CPSV-AP export passes CPSV-AP 3.2.0's SHACL shapes, and every HSDS
export validates against HSDS 3.0's compiled schema.

## What's still missing

| Need | Why | Today |
| --- | --- | --- |
| **Eligibility as data** | In the US the hard part is usually who qualifies: income limits, household size, residency, age. | `service.requirements` with their evidence, and `rules` in plain words that say how each is checked. A person always decides. We haven't found a US standard for eligibility rules that states share and we could adopt. |
| **A US life events list** | The federal list covers a handful of cross-agency moments, not every service. | The EU vocabulary, which has fewer than 15 life events, plus the federal life experiences where they apply. |
| **Codes for what a service is about** | CPSV-AP uses the COFOG classification and EU data themes; the US has no service taxonomy shared across states. | Not filled in: we haven't found an open US taxonomy we could adopt. |

## Blueprints

[`blueprints/`](../blueprints/) has state-neutral charters for services every state runs. Each fills in
what states share (what's needed, the decisions only a person makes, the safeguards, and the federal
program where there is one) and leaves what differs as `[BRACKETED]` placeholders, listed under
`x-blueprint.fill_in`.

## Sources

- European Commission, SEMIC, [CPSV-AP 3.2.0](https://semiceu.github.io/CPSV-AP/releases/3.2.0), and the
  EU Publications Office vocabularies it recommends.
- Open Referral, [Human Services Data Specification 3.0](https://openreferral.readthedocs.io/).
- [schema.org GovernmentService](https://schema.org/GovernmentService).
- GSA, [Assistance Listings](https://sam.gov/content/assistance-listings); OMB, [Federal Program Inventory](https://fpi.omb.gov/).
- OMB, [federal customer life experiences](https://www.performance.gov/cx/projects/).
- US Census Bureau, [2020 geographic codes](https://www2.census.gov/geo/docs/reference/codes2020/).
- [Common Agent Roles](https://github.com/dotmind-org/common-agent-roles), the standard the charters follow.
