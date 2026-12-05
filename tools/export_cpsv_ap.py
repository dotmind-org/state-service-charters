"""Export an AI Service Charter's service description as CPSV-AP 3.2 JSON-LD.

    python export_cpsv_ap.py charter.yaml [--base https://services.example.gov/] > service.jsonld

The EU's Core Public Service Vocabulary Application Profile (CPSV-AP) describes what a public
service is. A charter's `service` section uses its terms, so any catalog that reads CPSV-AP can
list the service. What only concerns agents (roles, queues, messages, guardrails) isn't exported.

Mapping (charter -> CPSV-AP):
  id, name, description         -> cpsv:PublicService identifier, title, description
  service.competent_authority   -> m8g:hasCompetentAuthority (m8g:PublicOrganisation, with dct:spatial)
  service.area                  -> dct:spatial (dct:Location)
  service.processing_time       -> m8g:processingTime (xsd:duration)
  service.requirements          -> m8g:holdsRequirement (m8g:Requirement), with m8g:hasSupportingEvidence
                                   (m8g:Evidence); a rule's `requirement` becomes the requirement's m8g:fulfils
  rules                         -> cpsv:follows (cpsv:Rule), implementing the legal sources (eli:LegalResource)
  service.outputs, costs, channels -> cpsv:produces, m8g:hasCost, m8g:hasChannel
  service.life_events, business_events -> m8g:isGroupedBy (m8g:LifeEvent, m8g:BusinessEvent)
  service.related_services, requires   -> m8g:relatedService, dct:requires
  service.described_at          -> dct:isReferencedBy
Needs PyYAML.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any, Dict, List

import yaml

M8G, CPSV, DCT = "http://data.europa.eu/m8g/", "http://purl.org/vocab/cpsv#", "http://purl.org/dc/terms/"
SKOS, ELI, LOCN = "http://www.w3.org/2004/02/skos/core#", "http://data.europa.eu/eli/ontology#", "http://www.w3.org/ns/locn#"
XSD = "http://www.w3.org/2001/XMLSchema#"
CURRENCY = "http://publications.europa.eu/resource/authority/currency/"

CONTEXT = {
    "m8g": M8G, "cpsv": CPSV, "dct": DCT, "skos": SKOS, "eli": ELI, "locn": LOCN, "xsd": XSD,
    "PublicService": "cpsv:PublicService", "PublicOrganisation": "m8g:PublicOrganisation",
    "Requirement": "m8g:Requirement", "Evidence": "m8g:Evidence", "Output": "m8g:Output", "Cost": "m8g:Cost",
    "Channel": "m8g:Channel", "Rule": "cpsv:Rule", "LegalResource": "eli:LegalResource",
    "Event": "m8g:Event", "LifeEvent": "m8g:LifeEvent", "BusinessEvent": "m8g:BusinessEvent", "Location": "dct:Location",
    "Concept": "skos:Concept",
    "identifier": "dct:identifier", "title": "dct:title", "description": "dct:description",
    "prefLabel": "skos:prefLabel", "geographicName": "locn:geographicName",
    "spatial": {"@id": "dct:spatial", "@type": "@id"},
    "hasCompetentAuthority": {"@id": "m8g:hasCompetentAuthority", "@type": "@id"},
    "processingTime": {"@id": "m8g:processingTime", "@type": "xsd:duration"},
    "holdsRequirement": {"@id": "m8g:holdsRequirement", "@type": "@id"},
    "hasSupportingEvidence": {"@id": "m8g:hasSupportingEvidence", "@type": "@id"},
    "fulfils": {"@id": "m8g:fulfils", "@type": "@id"},
    "follows": {"@id": "cpsv:follows", "@type": "@id"},
    "implements": {"@id": "cpsv:implements", "@type": "@id"},
    "hasLegalResource": {"@id": "m8g:hasLegalResource", "@type": "@id"},
    "produces": {"@id": "cpsv:produces", "@type": "@id"},
    "hasCost": {"@id": "m8g:hasCost", "@type": "@id"},
    "hasValue": {"@id": "m8g:hasValue", "@type": "xsd:double"},
    "currency": {"@id": "m8g:currency", "@type": "@id"},
    "ifAccessedThrough": {"@id": "m8g:ifAccessedThrough", "@type": "@id"},
    "hasChannel": {"@id": "m8g:hasChannel", "@type": "@id"},
    "type": {"@id": "dct:type", "@type": "@id"},
    "isGroupedBy": {"@id": "m8g:isGroupedBy", "@type": "@id"},
    "relatedService": {"@id": "m8g:relatedService", "@type": "@id"},
    "hasRelatedService": {"@id": "m8g:hasRelatedService", "@type": "@id"},
    "requires": {"@id": "dct:requires", "@type": "@id"},
    "isReferencedBy": {"@id": "dct:isReferencedBy", "@type": "@id"},
    "relation": {"@id": "dct:relation", "@type": "@id"},
}

CHANNEL_LABEL = {"online": "Website", "app": "Mobile app", "phone": "Telephone", "in_person": "In person",
                 "mail": "Post", "email": "E-mail", "assisted": "Assisted service"}


def _slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-") or "x"


def _lang(text: str, lang: str = "en") -> Dict[str, str]:
    return {"@value": str(text), "@language": lang}


def export(doc: Dict[str, Any], base: str | None = None) -> Dict[str, Any]:
    svc = doc.get("service")
    if not svc:
        raise ValueError("this charter has no `service` section to export")
    sid = doc["id"]
    root = (base.rstrip("/") + "/" + sid + "/") if base else f"urn:common-agent-roles:{sid}:"

    def iri(kind: str, local: str) -> str:
        return f"{root}{kind}/{_slug(local)}" if base else f"{root}{kind}:{_slug(local)}"

    graph: List[Dict[str, Any]] = []
    locations: Dict[str, str] = {}

    def location(name: str) -> str:
        if name not in locations:
            locations[name] = iri("location", name)
            graph.append({"@id": locations[name], "@type": "Location", "geographicName": _lang(name)})
        return locations[name]

    service_iri = iri("service", sid)
    ps: Dict[str, Any] = {"@id": service_iri, "@type": "PublicService",
                          "identifier": svc.get("identifier") or sid,
                          "title": _lang(doc["name"]), "description": _lang(doc.get("description") or doc["name"])}

    authorities = []
    for a in svc["competent_authority"]:
        a_iri = iri("organisation", a.get("identifier") or a["name"])
        graph.append({"@id": a_iri, "@type": "PublicOrganisation", "prefLabel": _lang(a["name"]),
                      "spatial": [location(a["area"])], **({"identifier": a["identifier"]} if a.get("identifier") else {})})
        authorities.append(a_iri)
    ps["hasCompetentAuthority"] = authorities
    if svc.get("area"):
        ps["spatial"] = [location(x) for x in svc["area"]]
    if svc.get("processing_time"):
        ps["processingTime"] = svc["processing_time"]
    if svc.get("described_at"):
        ps["isReferencedBy"] = svc["described_at"]

    sources = {s["id"]: s for s in doc.get("sources", [])}
    legal = []
    for lid in svc.get("legal_sources", []):
        s = sources[lid]
        node = {"@id": s.get("url") or iri("legal", lid), "@type": "LegalResource", "identifier": lid,
                "title": _lang(s["title"])}
        graph.append(node)
        legal.append(node["@id"])
    if legal:
        ps["hasLegalResource"] = legal

    rule_iris = {}
    for r in doc.get("rules", []):
        rule_iris[r["id"]] = iri("rule", r["id"])
        node = {"@id": rule_iris[r["id"]], "@type": "Rule", "identifier": r["id"], "title": _lang(r["id"]),
                "description": _lang(r["text"])}
        if legal:
            node["implements"] = legal
        graph.append(node)
    if rule_iris:
        ps["follows"] = list(rule_iris.values())

    reqs = []
    for q in svc.get("requirements", []):
        q_iri = iri("requirement", q["id"])
        evidence = []
        for ev in q.get("evidence", []):
            e_iri = iri("evidence", ev["id"])
            node = {"@id": e_iri, "@type": "Evidence", "identifier": ev["id"], "title": _lang(ev["name"])}
            if ev.get("description"):
                node["description"] = _lang(ev["description"])
            graph.append(node)
            evidence.append(e_iri)
        node = {"@id": q_iri, "@type": "Requirement", "identifier": q["id"], "title": _lang(q["name"])}
        if evidence:
            node["hasSupportingEvidence"] = evidence
        fulfils = [rule_iris[r["id"]] for r in doc.get("rules", []) if r.get("requirement") == q["id"]]
        if fulfils:
            node["fulfils"] = fulfils
        graph.append(node)
        reqs.append(q_iri)
    if reqs:
        ps["holdsRequirement"] = reqs

    outs = []
    for o in svc.get("outputs", []):
        o_iri = iri("output", o["id"])
        node = {"@id": o_iri, "@type": "Output", "identifier": o["id"], "title": _lang(o["name"])}
        if o.get("description"):
            node["description"] = _lang(o["description"])
        graph.append(node)
        outs.append(o_iri)
    if outs:
        ps["produces"] = outs

    channel_iris = {}
    concepts: Dict[str, str] = {}
    for c in svc.get("channels", []):
        channel_iris[c["id"]] = iri("channel", c["id"])
        t = c["type"]
        if t not in concepts:
            concepts[t] = f"https://www.dotmind.org/standard/channel-type/{t}"
            graph.append({"@id": concepts[t], "@type": "Concept", "prefLabel": _lang(CHANNEL_LABEL[t])})
        desc = c["description"] + (f" Opening hours: {c['opening_hours']}." if c.get("opening_hours") else "")
        node = {"@id": channel_iris[c["id"]], "@type": "Channel", "identifier": c["id"], "type": concepts[t],
                "description": _lang(desc)}
        if c.get("processing_time"):
            node["processingTime"] = c["processing_time"]
        graph.append(node)
    if channel_iris:
        ps["hasChannel"] = list(channel_iris.values())

    costs = []
    for c in svc.get("costs", []):
        c_iri = iri("cost", c["id"])
        node = {"@id": c_iri, "@type": "Cost", "identifier": c["id"], "description": _lang(c["description"])}
        if c.get("value") is not None:
            node["hasValue"] = float(c["value"])
        if c.get("currency"):
            cur = CURRENCY + c["currency"]
            node["currency"] = cur
            if cur not in concepts:
                concepts[cur] = cur
                graph.append({"@id": cur, "@type": "Concept", "prefLabel": _lang(c["currency"])})
        if c.get("channel"):
            node["ifAccessedThrough"] = channel_iris[c["channel"]]
        graph.append(node)
        costs.append(c_iri)
    if costs:
        ps["hasCost"] = costs

    events = []
    for kind, cls in (("life_events", "LifeEvent"), ("business_events", "BusinessEvent")):
        for name in svc.get(kind, []):
            e_iri = iri("event", name)
            graph.append({"@id": e_iri, "@type": ["Event", cls], "identifier": _slug(name), "title": _lang(name),
                          "hasRelatedService": [service_iri]})
            events.append(e_iri)
    if events:
        ps["isGroupedBy"] = events
    for key, prop in (("related_services", "relatedService"), ("requires", "requires")):
        if svc.get(key):
            ps[prop] = [x if ":" in x else iri("service", x) for x in svc[key]]

    graph.insert(0, ps)
    return {"@context": CONTEXT, "@graph": graph}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("charter")
    ap.add_argument("--base", help="Base address for the identifiers, e.g. https://services.example.gov/")
    a = ap.parse_args(argv)
    doc = yaml.safe_load(Path(a.charter).read_text(encoding="utf-8"))
    try:
        out = export(doc, a.base)
    except ValueError as exc:
        print(f"{a.charter}: {exc}", file=sys.stderr)
        return 1
    json.dump(out, sys.stdout, indent=2, ensure_ascii=False)
    print()
    return 0


if __name__ == "__main__":
    sys.exit(main())
