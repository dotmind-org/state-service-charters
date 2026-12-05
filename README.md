# State Service Charters

Open descriptions of US state services, written so that people and AI agents can use them: who runs a
service, what you need, what it costs, how to reach a person, the law behind it, and the decisions only
a person can make.

Each service is an **AI Service Charter**, the file defined by
[Common Agent Roles](https://github.com/dotmind-org/common-agent-roles), the draft open standard for AI
agents in public services. Each charter's description of the service follows the EU's
[CPSV-AP](https://semiceu.github.io/CPSV-AP/releases/3.2.0), so it can be exported as linked data and
checked with Europe's published tools. It also exports as Open Referral HSDS 3.0, the format 211s and
community resource directories use, and as schema.org GovernmentService for search engines. Codes come
from published lists (EU vocabularies, SAM.gov Assistance Listings, Census codes, the federal life
experiences); nothing is invented, and a fact with no source stays empty.

A charter doesn't create a service or change its rules; those come from law and the agency's policy. It
sets how AI agents may help with the service, and a named owner at the agency signs it off. Nothing here
is signed yet, so everything in this repo is a **draft charter** (for one state's service) or a
**blueprint** (a state-neutral draft charter to adapt).

> **Drafts, not official information.** Everything here was written by dotmind from public web pages.
> No agency has reviewed it. Fees, phone numbers and rules can be wrong or out of date. Don't rely on
> it to use a service: go to the agency. Agencies are welcome to correct it (see below).

## What's here

| Folder | What it holds |
| --- | --- |
| [`profile/`](profile/) | A US state profile of CPSV-AP: a crosswalk to HSDS, schema.org and US sources, and what's still missing |
| [`codelists/`](codelists/) | The published vocabularies the codes come from, each with its source |
| [`blueprints/`](blueprints/) | State-neutral charters for services every state runs, with `[BRACKETED]` parts for each state to fill in |
| [`states/de/`](states/de/) | Delaware: an inventory of 391 services across every State agency and the courts, and draft charters for 16 of them |
| [`tools/`](tools/) | The charter validator and the CPSV-AP, HSDS and schema.org exporters, copied from Common Agent Roles, and the blueprint generator |

## Blueprints

| Blueprint | Kind | Risk tier |
| --- | --- | --- |
| [Request a birth certificate](blueprints/birth-certificate/charter.yaml) | request | medium |
| [File a claim for unemployment insurance](blueprints/unemployment-claim/charter.yaml) | apply | high |
| [Renew a vehicle registration](blueprints/vehicle-registration-renewal/charter.yaml) | renew | low |
| [Ask for public records](blueprints/public-records-request/charter.yaml) | request | low |
| [Make a complaint about a child care provider](blueprints/child-care-complaint/charter.yaml) | report | high |

To start a new state: copy a blueprint into `states/<state>/services/<service>/`, replace every
`[BRACKETED]` part with the state's facts and sources, and run the checks.

## How a draft becomes reviewed

A charter stays marked `illustrative: true`, with "draft" in its owner field, until the agency that
runs the service has checked every fact and a named official has signed it off. Then the agency's
reviewed version replaces the draft. If you work for an agency and want to review one, open an issue or
write to hello@dotmind.org.

## Check it

```
pip install -r tools/requirements.txt
python tools/validate_charter.py blueprints/*/charter.yaml states/*/services/*/charter.yaml
python tools/export_cpsv_ap.py states/de/services/birth-certificate/charter.yaml
python tools/export_hsds.py states/de/services/birth-certificate/charter.yaml
python tools/export_schema_org.py states/de/services/birth-certificate/charter.yaml
```

Every change is checked the same way on GitHub.

## Licence

The charters, summaries, inventory and prose are licensed under
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/): reuse them freely, including commercially,
with credit to "State Service Charters, by dotmind (dotmind.org)" and a link to this repository. The
tools and schema are under the Apache License 2.0 ([`LICENSE-CODE`](LICENSE-CODE)). Facts about
services come from the agencies' own public pages, linked in each charter.
