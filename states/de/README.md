# Delaware

**Drafts, written by dotmind from public web pages in December 2026. No agency has reviewed them.**
Fees, phone numbers, offices and rules can be wrong or out of date. Each charter is marked
`illustrative: true` and says "draft" in its owner field.

## Inventory

`inventory.json` and `inventory.csv` list **391 services** that residents and businesses use with the State
of Delaware, from every department, independent agency, elected office and the courts. County and city
services aren't included. Information pages are kept separately, not counted as services.

It's built from:

- the State's service listings, the [Go DE services directory](https://go.delaware.gov/services-directory/search?query=all)
  and [Delaware.gov Online Services](https://delaware.gov/guides/online-services/);
- the [State directory](https://delaware.gov/state-directory), which gives every service its department;
- each agency's own website, read page by page and checked by hand, for services the listings miss, such as
  SNAP, Medicaid, WIC, REAL ID, voter registration, professional licences and expungement;
- the courts' forms library, for court services such as protection from abuse orders, divorce, custody,
  guardianship and landlord-tenant cases;
- forms published on State websites, linked to the services they belong to.

| Every service has | Share |
| --- | --- |
| A department | 100% |
| A description | 93% |
| A kind of interaction, checked by hand | 100% |
| An audience | 73% |
| A life or business event | 29% |
| A federal Assistance Listing | 4% |
| Linked forms | 41% |
| A working link | 95% |

Kinds of interaction were checked by hand from each name and page, not confirmed by the agencies. Life
and business events are Delaware's own labels (`life_events`, `business_events`) and codes from the EU
vocabularies CPSV-AP recommends (`eu_life_events`, `eu_business_events`), matched from service names only
where the EU definition clearly covers the service (`eu_events_inferred`). Federal programs
(`assistance_listings`) and federal life experiences come from [`federal_programs.json`](federal_programs.json),
which gives the source of each. Forms outside the courts were linked
automatically and some links are wrong: check them before relying on them. Each entry keeps its id when
the inventory is rebuilt, so charters can point to it. `inventory.cpsv-ap.jsonld` is the same list as
CPSV-AP linked data; it passes the CPSV-AP 3.2.0 SHACL shapes. It's not an official list: check each entry
with the agency.

## Draft charters

16 services, two or three for each kind of interaction, from eleven offices in eight departments.

| Service | Kind | Agency | Risk tier |
| --- | --- | --- | --- |
| [File a claim for unemployment insurance](services/unemployment-claim/charter.yaml) | apply | Division of Unemployment Insurance (DOL) | high |
| [Weekly unemployment claims](services/unemployment-weekly-claims/charter.yaml) | apply ¹ | Division of Unemployment Insurance (DOL) | high |
| [Apply for public housing or a housing voucher](services/housing-waiting-list/charter.yaml) | apply | Delaware State Housing Authority | high |
| [Fishing and hunting licenses](services/fishing-hunting-licenses/charter.yaml) | apply | Division of Fish and Wildlife (DNREC) | low |
| [Register a boat](services/boat-registration/charter.yaml) | apply ¹ | Division of Fish and Wildlife (DNREC) | low |
| [Register to sell to the State](services/vendor-registration/charter.yaml) | apply ¹ | Government Support Services (OMB) | low |
| [Renew a boat registration](services/boat-registration-renewal/charter.yaml) | renew | Division of Fish and Wildlife (DNREC) | low |
| [Renew a vehicle registration](services/vehicle-registration-renewal/charter.yaml) | renew | Division of Motor Vehicles (DelDOT) | low |
| [Pay a bill from DNREC](services/dnrec-billing/charter.yaml) | pay | DNREC | low |
| [Request a Delaware birth certificate](services/birth-certificate/charter.yaml) | request | Office of Vital Statistics (DHSS) | medium |
| [Ask for public records (FOIA)](services/foia-request/charter.yaml) | request | Every State agency | low |
| [Check on a state income tax refund](services/tax-refund-status/charter.yaml) | request ¹ | Division of Revenue (Finance) | medium |
| [Find licensed child care](services/child-care-search/charter.yaml) | request ¹ | Office of Child Care Licensing (DOE) | low |
| [Make a complaint about a child care provider](services/child-care-complaint/charter.yaml) | report | Office of Child Care Licensing (DOE) | high |
| [Report a work injury](services/workers-comp-first-report/charter.yaml) | report | Office of Workers' Compensation (DOL) | medium |
| [Reserve a campsite or cabin in a state park](services/state-park-camping/charter.yaml) | book | Division of Parks and Recreation (DNREC) | low |

¹ The inventory calls these "register", "find" or "account". A charter has six kinds of interaction
(apply, renew, pay, request, report, book), so registering is filed as apply, finding something out as
request, and an account as apply.

Each folder has `charter.yaml`, `sources/guide.md` (a plain-language summary of the public pages, with
their addresses; agents answer from this and nothing else), and the charter exported three ways:
`charter.cpsv-ap.jsonld` (CPSV-AP), `charter.hsds.json` (Open Referral HSDS 3.0) and
`charter.schema-org.jsonld` (schema.org). Phone numbers, street addresses and contacts come from the agency
pages; ZIP codes aren't given there, so they're missing.

No state systems are connected. Agents working from these charters can explain, take a question or
request, and pass it to staff. They never move money, and a person makes every decision. Where a
service's own system asks for a Social Security number, the charter says agents never ask for it.

## What the agency should check first

- **Vehicle registration fees.** The DMV fee page didn't show amounts when read. The $40 and $20 come
  from a DMV form dated November 2025 and the Delaware Code.
- **DNREC billing.** The public pages say little about the billing portal; this is the thinnest draft.
- **FOIA.** There's no single number to call: each agency has its own FOIA coordinator.
- **Housing.** The waiting list is shared by five housing authorities; this draft is written for the
  Delaware State Housing Authority's part.
- **Spanish.** The Spanish texts are dotmind's own translations and need checking by a native speaker.
