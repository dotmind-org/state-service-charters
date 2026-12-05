"""Export an AI Service Charter's service description as an Open Referral HSDS 3.0 service.

    python export_hsds.py charter.yaml > service.json

The Human Services Data Specification (HSDS, "the Open Referral format") is how 211s and community
resource directories in the US publish services. This writes one service in HSDS 3.0's compiled
form (schema/compiled/service.json in the HSDS repository), with its organization and details nested.
Only what the charter states is exported; nothing is filled in.

Mapping (charter -> HSDS 3.0):
  id, name, description         -> service id (a UUID derived from the charter id), name, description
  service.status                -> status (required by HSDS: the export stops if it's missing)
  service.competent_authority   -> organization (its name)
  service.described_at, online channel url -> url
  service.requirements          -> eligibility_description (their names); evidence -> required_documents
  service.channels              -> application_process (their descriptions); phones; in-person addresses
                                   -> service_at_locations with a physical location and address
  service.contact_points        -> contacts, phones, schedules (opening hours as text, never guessed)
  service.costs                 -> cost_options, fees_description
  service.processing_time       -> wait_time (the ISO 8601 duration as written)
  service.languages             -> languages (name and BCP 47 code)
  service.area, area_codes      -> service_areas (Census GEOID in the description)
  service.assistance_listings   -> funding (the federal agency and program, with the listing number)
Needs PyYAML.
"""
from __future__ import annotations

import argparse
import json
import sys
import uuid
from pathlib import Path
from typing import Any, Dict, List

import yaml

CODELISTS = Path(__file__).resolve().parent.parent / "codelists"
LANGUAGES = json.loads((CODELISTS / "languages.json").read_text(encoding="utf-8"))["map"]


def export(doc: Dict[str, Any]) -> Dict[str, Any]:
    svc = doc.get("service")
    if not svc:
        raise ValueError("this charter has no `service` section to export")
    if not svc.get("status"):
        raise ValueError("HSDS needs service.status (active, inactive, defunct or temporarily closed)")
    sid = doc["id"]

    def uid(kind: str, local: str = "") -> str:
        return str(uuid.uuid5(uuid.NAMESPACE_URL, f"urn:common-agent-roles:{sid}:{kind}:{local}"))

    service_id = uid("service")
    auth = svc["competent_authority"][0]
    org_id = uid("organization", auth["name"])
    out: Dict[str, Any] = {"id": service_id, "organization_id": org_id, "name": doc["name"],
                           "description": doc.get("description") or doc["name"], "status": svc["status"]}
    online = [c for c in svc.get("channels", []) if c["type"] == "online" and c.get("url")]
    url = svc.get("described_at") or (online[0]["url"] if online else "")
    if url:
        out["url"] = url
    emails = [c["email"] for c in svc.get("contact_points", []) if c.get("email")]
    if emails:
        out["email"] = emails[0]
    if svc.get("requirements"):
        out["eligibility_description"] = "; ".join(r["name"] for r in svc["requirements"])
    if svc.get("channels"):
        out["application_process"] = " ".join(c["description"].rstrip(".") + "." for c in svc["channels"])
    if svc.get("costs"):
        out["fees_description"] = " ".join(c["description"].rstrip(".") + "." for c in svc["costs"])
    if svc.get("processing_time"):
        out["wait_time"] = svc["processing_time"]
    out["organization"] = {"id": org_id, "name": auth["name"], "description": auth["name"]}

    phones: List[Dict[str, Any]] = []
    schedules: List[Dict[str, Any]] = []
    contacts: List[Dict[str, Any]] = []

    def langs(tags) -> List[Dict[str, Any]]:
        res = []
        for t in tags:
            m = LANGUAGES.get(t.split("-")[0].lower())
            res.append({"id": uid("language", t), "code": t, **({"name": m["label"]} if m else {})})
        return res

    for c in svc.get("contact_points", []):
        contact = {"id": uid("contact", c["id"]), "service_id": service_id}
        if c.get("name"):
            contact["name"] = c["name"]
        if c.get("email"):
            contact["email"] = c["email"]
        for i, number in enumerate(c.get("phones", [])):
            p = {"id": uid("phone", f"{c['id']}-{i}"), "service_id": service_id, "number": number}
            if c.get("name"):
                p["description"] = c["name"]
            if c.get("languages"):
                p["languages"] = langs(c["languages"])
            phones.append(p)
        if c.get("hours"):
            schedules.append({"id": uid("schedule", c["id"]), "service_id": service_id,
                              "description": c["hours"] + (f" ({c['name']})" if c.get("name") else "")})
        contacts.append(contact)
    locations = []
    for c in svc.get("channels", []):
        for i, number in enumerate(c.get("phones", [])):
            phones.append({"id": uid("phone", f"{c['id']}-{i}"), "service_id": service_id, "number": number,
                           "description": c["description"]})
        if c.get("opening_hours"):
            schedules.append({"id": uid("schedule", c["id"]), "service_id": service_id,
                              "description": f"{c['opening_hours']} ({c['description']})"})
        if c.get("address") and c["address"].get("postal_code"):   # HSDS addresses need a postal code
            a, loc_id = c["address"], uid("location", c["id"])
            locations.append({"id": uid("service_at_location", c["id"]), "service_id": service_id, "location_id": loc_id,
                              "location": {"id": loc_id, "location_type": "physical", "name": c["description"],
                                           "addresses": [{"id": uid("address", c["id"]), "location_id": loc_id,
                                                          "address_1": a["street"], "city": a["city"],
                                                          "state_province": a["state"], "postal_code": a["postal_code"],
                                                          "country": "US", "address_type": "physical"}]}})
    if phones:
        out["phones"] = phones
    if schedules:
        out["schedules"] = schedules
    if contacts:
        out["contacts"] = contacts
    if locations:
        out["service_at_locations"] = locations

    areas = [{"id": uid("area", a), "service_id": service_id, "name": a} for a in svc.get("area", [])]
    areas += [{"id": uid("area", "geoid-" + a["code"]), "service_id": service_id, "name": a["name"],
               "description": f"Census GEOID {a['code']}"} for a in svc.get("area_codes", [])]
    if areas:
        out["service_areas"] = areas
    if svc.get("languages"):
        out["languages"] = [dict(x, service_id=service_id) for x in langs(svc["languages"])]
    docs = []
    for r in svc.get("requirements", []):
        for ev in r.get("evidence", []):
            d = {"id": uid("document", ev["id"]), "service_id": service_id, "document": ev["name"]}
            if ev.get("url"):
                d["uri"] = ev["url"]
            docs.append(d)
    if docs:
        out["required_documents"] = docs
    costs = []
    for c in svc.get("costs", []):
        o = {"id": uid("cost", c["id"]), "service_id": service_id, "option": c["description"]}
        if c.get("value") is not None:
            o["amount"] = float(c["value"])
        if c.get("currency"):
            o["currency"] = c["currency"]
        costs.append(o)
    if costs:
        out["cost_options"] = costs
    if svc.get("assistance_listings"):
        out["funding"] = [{"id": uid("funding", x["number"]), "service_id": service_id,
                           "source": f"{x['agency']}: {x['program']} (Assistance Listing {x['number']})"}
                          for x in svc["assistance_listings"]]
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("charter")
    a = ap.parse_args(argv)
    doc = yaml.safe_load(Path(a.charter).read_text(encoding="utf-8"))
    try:
        out = export(doc)
    except ValueError as exc:
        print(f"{a.charter}: {exc}", file=sys.stderr)
        return 1
    json.dump(out, sys.stdout, indent=2, ensure_ascii=False)
    print()
    return 0


if __name__ == "__main__":
    sys.exit(main())
