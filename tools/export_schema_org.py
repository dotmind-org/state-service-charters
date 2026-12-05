"""Export an AI Service Charter's service description as schema.org GovernmentService JSON-LD.

    python export_schema_org.py charter.yaml > service.jsonld

schema.org is what search engines and general AI assistants read on web pages. Put the output in a
<script type="application/ld+json"> tag on the service's page so they describe the service from the
agency's own facts. Only what the charter states is exported; nothing is filled in.

Mapping (charter -> schema.org):
  name, description             -> GovernmentService name, description
  service.competent_authority   -> provider (GovernmentOrganization)
  service.area, area_codes      -> areaServed (AdministrativeArea; the Census GEOID as identifier)
  service.described_at          -> url
  service.channels              -> availableChannel (ServiceChannel: serviceUrl, servicePhone,
                                   serviceLocation with its PostalAddress, availableLanguage, processingTime)
  service.contact_points        -> availableChannel (ServiceChannel with servicePhone / serviceUrl)
  service.costs                 -> offers (Offer: description, price, priceCurrency)
  service.assistance_listings   -> identifier (PropertyValue: Assistance Listing number)
  service.outputs               -> produces (Thing, by name)
Needs PyYAML.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, List

import yaml

CODELISTS = Path(__file__).resolve().parent.parent / "codelists"
CHANNEL_TYPES = json.loads((CODELISTS / "channel-types.json").read_text(encoding="utf-8"))["map"]


def export(doc: Dict[str, Any]) -> Dict[str, Any]:
    svc = doc.get("service")
    if not svc:
        raise ValueError("this charter has no `service` section to export")
    out: Dict[str, Any] = {"@context": "https://schema.org", "@type": "GovernmentService", "name": doc["name"],
                           "description": doc.get("description") or doc["name"]}
    if svc.get("described_at"):
        out["url"] = svc["described_at"]
    if svc.get("identifier"):
        out["identifier"] = [svc["identifier"]]
    providers = [{"@type": "GovernmentOrganization", "name": a["name"]} for a in svc["competent_authority"]]
    out["provider"] = providers[0] if len(providers) == 1 else providers
    areas: List[Dict[str, Any]] = [{"@type": "AdministrativeArea", "name": a} for a in svc.get("area", [])]
    areas += [{"@type": "AdministrativeArea", "name": a["name"], "identifier": a["code"]} for a in svc.get("area_codes", [])]
    if areas:
        out["areaServed"] = areas
    channels = []
    for c in svc.get("channels", []):
        ch: Dict[str, Any] = {"@type": "ServiceChannel", "description": c["description"]}
        t = CHANNEL_TYPES.get(c["type"])
        if t:
            ch["name"] = t["label"]
        if c.get("url"):
            ch["serviceUrl"] = c["url"]
        if c.get("phones"):
            ch["servicePhone"] = [{"@type": "ContactPoint", "telephone": n} for n in c["phones"]]
        if c.get("address"):
            a = c["address"]
            ch["serviceLocation"] = {"@type": "Place", "address": {
                "@type": "PostalAddress", "streetAddress": a["street"], "addressLocality": a["city"],
                "addressRegion": a["state"], "addressCountry": "US",
                **({"postalCode": a["postal_code"]} if a.get("postal_code") else {})}}
        langs = c.get("languages") or svc.get("languages")
        if langs:
            ch["availableLanguage"] = langs
        if c.get("processing_time") or svc.get("processing_time"):
            ch["processingTime"] = c.get("processing_time") or svc["processing_time"]
        channels.append(ch)
    for c in svc.get("contact_points", []):
        if not (c.get("phones") or c.get("url")):
            continue
        ch = {"@type": "ServiceChannel"}
        if c.get("name"):
            ch["name"] = c["name"]
        if c.get("hours"):
            ch["description"] = c["hours"]
        if c.get("url"):
            ch["serviceUrl"] = c["url"]
        if c.get("phones"):
            ch["servicePhone"] = [{"@type": "ContactPoint", "telephone": n,
                                   **({"availableLanguage": c["languages"]} if c.get("languages") else {})}
                                  for n in c["phones"]]
        channels.append(ch)
    if channels:
        out["availableChannel"] = channels
    offers = []
    for c in svc.get("costs", []):
        o: Dict[str, Any] = {"@type": "Offer", "description": c["description"]}
        if c.get("value") is not None:
            o["price"] = c["value"]
        if c.get("currency"):
            o["priceCurrency"] = c["currency"]
        offers.append(o)
    if offers:
        out["offers"] = offers
    if svc.get("assistance_listings"):
        out["identifier"] = out.get("identifier", []) + [
            {"@type": "PropertyValue", "propertyID": "Assistance Listing", "value": x["number"],
             "name": x["program"], "url": f"https://fpi.omb.gov/program/{x['number']}"} for x in svc["assistance_listings"]]
    if svc.get("outputs"):
        out["produces"] = [{"@type": "Thing", "name": o["name"]} for o in svc["outputs"]]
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
