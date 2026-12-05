#!/usr/bin/env python3
"""Validate an AI Service Charter (Common Agent Roles, versions 0.1 to 0.6, drafts).

    python validate_charter.py charter.yaml [more.yaml ...]

Stand-alone: needs only PyYAML and jsonschema, not any particular agent
framework. It checks the file's shape against the JSON Schema for its version,
then its meaning (SPEC.md, "Rules for a valid charter"): references
resolve, every role in use says where a person decides, and every language the
service writes in has its own AI notice. Exit code 0 when every charter is valid.
"""
from __future__ import annotations

import json
import string
import sys
from pathlib import Path
from typing import Any, Dict, List

import yaml
from jsonschema import Draft202012Validator

SCHEMAS = Path(__file__).resolve().parent.parent / "schema"
CODELISTS = Path(__file__).resolve().parent.parent / "codelists"


def _codes(name: str) -> set:
    try:
        return {c["code"] for c in json.loads((CODELISTS / name).read_text(encoding="utf-8"))["concepts"]}
    except (OSError, ValueError, KeyError):
        return set()
VERSIONS = ("0.1", "0.2", "0.3", "0.4", "0.5", "0.6")
LATEST = VERSIONS[-1]


def _ids(items: List[Dict[str, Any]], key: str, what: str, errors: List[str]) -> set:
    seen = set()
    for item in items:
        value = item.get(key)
        if value in seen:
            errors.append(f"{what} '{value}' is listed twice")
        seen.add(value)
    return seen


def meaning(doc: Dict[str, Any]) -> List[str]:
    """The rules a schema can't express. Returns a list of problems."""
    errors: List[str] = []
    so = doc.get("signoff", {})
    sources = _ids(doc.get("sources", []), "id", "source", errors)
    rules = _ids(doc.get("rules", []), "id", "rule", errors)
    queues = _ids(doc.get("queues", []), "id", "queue", errors)
    _ids(doc.get("messages", []), "id", "message", errors)
    systems = _ids(doc.get("systems", []), "name", "system", errors)
    if sources & rules:
        errors.append(f"ids used for both a source and a rule: {sorted(sources & rules)}")

    if doc.get("default_queue") not in queues:
        errors.append(f"default_queue '{doc.get('default_queue')}' isn't one of the queues")

    for name, role in (doc.get("roles") or {}).items():
        if role.get("enabled", True) is False or name == "learn":
            continue
        if not str(role.get("person_decides", "")).strip():
            errors.append(f"roles.{name}.person_decides is empty: if you can't say where a person decides, "
                          "the design isn't ready")
        for ref in role.get("uses", []):
            if ref not in sources and ref not in rules:
                errors.append(f"roles.{name}.uses names '{ref}', which isn't a source or a rule")
        for tool in role.get("systems", []):
            if tool.split(".", 1)[0] not in systems:
                errors.append(f"roles.{name}.systems names '{tool}', but there's no system '{tool.split('.', 1)[0]}'")

    roles = doc.get("roles") or {}
    communicate = roles.get("communicate")
    if communicate and communicate.get("enabled", True) and not doc.get("messages"):
        errors.append("communicate is used but no approved messages are listed")

    own = so.get("language", "en")
    written = {m.get("language", "en") for m in doc.get("messages", []) if not m.get("staff_only")}
    for lang in sorted(written - {own} - set((so.get("translations") or {}).keys())):
        errors.append(f"messages are approved in '{lang}' but signoff.translations has no '{lang}' version of the "
                      "AI notice, the paused message and how to challenge")

    payments = doc.get("payments") or {}
    money = set(payments.get("money_tools", []))
    for tool in sorted(money):
        if tool.split(".", 1)[0] not in systems:
            errors.append(f"payments.money_tools names '{tool}', but there's no system '{tool.split('.', 1)[0]}'")
    for name, role in (doc.get("roles") or {}).items():
        for tool in role.get("systems", []):
            if tool in money:
                errors.append(f"roles.{name}.systems names '{tool}', which moves money: agents never do, only staff")

    svc = doc.get("service")
    source_ids = {s.get("id") for s in doc.get("sources", [])}
    if svc:
        reqs = svc.get("requirements", [])
        ids = ([r.get("id") for r in reqs] + [e.get("id") for r in reqs for e in r.get("evidence", [])]
               + [x.get("id") for k in ("outputs", "costs", "channels", "contact_points") for x in svc.get(k, [])])
        for dup in sorted({i for i in ids if ids.count(i) > 1}):
            errors.append(f"service: id '{dup}' is used more than once")
        channels = {c.get("id") for c in svc.get("channels", [])}
        for c in svc.get("costs", []):
            if c.get("channel") and c["channel"] not in channels:
                errors.append(f"service.costs.{c.get('id')}: channel '{c['channel']}' isn't in service.channels")
        for sid in svc.get("legal_sources", []):
            if sid not in source_ids:
                errors.append(f"service.legal_sources: '{sid}' isn't in sources")
        for key, listed in (("life_events", _codes("eu-life-events.json")), ("business_events", _codes("eu-business-events.json"))):
            for v in svc.get(key, []):
                if isinstance(v, str) and v.isupper() and v.isalpha() and len(v) <= 6 and listed and v not in listed:
                    errors.append(f"service.{key}: '{v}' looks like a code but isn't in the EU vocabulary "
                                  f"(codelists/eu-{key.replace('_', '-')}.json)")
        offered = set(svc.get("languages", []))
        if offered:
            for lang in sorted(written - offered):
                errors.append(f"messages are approved in '{lang}' but service.languages doesn't list it")
    req_ids = {r.get("id") for r in (svc or {}).get("requirements", [])}
    for r in doc.get("rules", []):
        if r.get("requirement") and r["requirement"] not in req_ids:
            errors.append(f"rules.{r.get('id')}: requirement '{r['requirement']}' isn't in service.requirements")

    gov = doc.get("governance") or {}
    if (gov.get("risk") or {}).get("tier") == "high" and not str(gov.get("impact_assessment", "")).strip():
        errors.append("governance.risk.tier is high but governance.impact_assessment is empty: assess the impact "
                      "before a high-risk service goes live")

    for m in doc.get("messages", []):
        try:
            list(string.Formatter().parse(m.get("text", "")))
        except ValueError as exc:
            errors.append(f"message '{m.get('id')}' has malformed blanks: {exc}")
    return errors


def validate(doc: Any) -> List[str]:
    if not isinstance(doc, dict):
        return ["the file must be a mapping (YAML) or object (JSON)"]
    name, _, version = str(doc.get("spec", "")).partition("/")
    if name != "common-agent-roles" or version not in VERSIONS:
        return [f"spec must be one of {', '.join('common-agent-roles/' + v for v in VERSIONS)}; got {doc.get('spec')!r}"]
    schema = json.loads((SCHEMAS / f"common-agent-roles-{version}.schema.json").read_text(encoding="utf-8"))
    shape = [f"{'.'.join(str(p) for p in e.absolute_path) or '(top)'}: {e.message}"
             for e in sorted(Draft202012Validator(schema).iter_errors(doc), key=lambda e: list(e.absolute_path))]
    return shape or meaning(doc)


def main(argv: List[str]) -> int:
    if not argv:
        print(__doc__)
        return 2
    ok = True
    for path in argv:
        try:
            doc = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
        except Exception as exc:  # noqa: BLE001
            print(f"INVALID  {path}\n  can't read it: {exc}")
            ok = False
            continue
        errors = validate(doc)
        if errors:
            ok = False
            print(f"INVALID  {path}")
            for err in errors:
                print(f"  - {err}")
        else:
            print(f"VALID    {path}  ({doc['spec']}, {doc['id']})")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
