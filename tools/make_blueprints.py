"""Writes the state-neutral blueprints in blueprints/ from the short descriptions below.

A blueprint is a charter with the parts every state shares filled in (what's needed, the decisions only
a person makes, the safeguards) and the parts that differ left as [BRACKETED] placeholders (the agency,
fees, phone numbers, the state's law). `fill_in` in each blueprint lists what a state must supply.

Run from the repository root: python tools/make_blueprints.py
"""
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent / "blueprints"


class Dumper(yaml.SafeDumper):
    def increase_indent(self, flow=False, indentless=False):
        return super().increase_indent(flow, False)


COMMON_FILL = ["[STATE]", "[AGENCY]", "[PHONE]", "[OFFICES]", "[WEBSITE]", "[OWNER]", "[LAW]",
               "service.area_codes: add the state's 2-digit Census code (GEOID), from the Census Bureau"]

BLUEPRINTS = [
    dict(
        slug="birth-certificate", interaction="request", risk="medium",
        name="Request a birth certificate",
        description="Ask for a certified copy of a birth certificate, for yourself, your child or a close family member.",
        agency="[AGENCY: the state's vital records office]",
        life_events=["BIR", "WOR"], federal_life_experiences=["Having a Child and Early Childhood"],
        guide="""# Requesting a birth certificate in [STATE]: a plain-language summary

BLUEPRINT. A state-neutral starting point written by dotmind. Replace every [BRACKETED] part with the
state's own facts, and have the agency check it, before any use.

[AGENCY] issues certified copies of birth certificates for births in [STATE]. Older records may be kept
by [the state archives].

You can ask for your own birth certificate, your child's, or one for certain close family members. If
the certificate isn't yours or your child's, you'll need proof of how you're related. Someone acting
for you, such as a lawyer, needs written authorization.

You need a photo ID, such as a driver's license, state ID or passport.

A certified copy costs [FEE]. Ordering online may add a service fee.

You can ask online at [WEBSITE], by mail, or in person at [OFFICES]. To talk to a person, call [PHONE].

Staff check every request and decide whether a copy can be issued. If they can't issue one, they tell
you why and what you can do.
""",
        requirements=[("REQ-ID", "Photo identification", [("EV-ID", "A photo ID, such as a driver's license, state ID or passport")]),
                      ("REQ-ENTITLED", "Entitled to the record", [("EV-SELF", "Your own or your child's record: your ID is enough"),
                                                                  ("EV-RELATION", "Proof of relationship, such as a birth or marriage certificate"),
                                                                  ("EV-AUTH", "Written authorization, for someone acting for you")])],
        outputs=[("OUT-COPY", "A certified copy of the birth certificate")],
        costs=[("COST-COPY", "[FEE] for each certified copy")],
        rules=[("R-ID", "Every request needs a photo ID.", "REQ-ID"),
               ("R-ENTITLED", "A request for someone other than yourself or your child needs proof of relationship or authorization.", "REQ-ENTITLED")],
        decisions=["Whether a copy can be issued", "Whether someone is entitled to the record", "Whether an ID is acceptable",
                   "Refunds and fee questions", "Every message that tells a resident a request can't be met"],
        fill_in=COMMON_FILL + ["[FEE]", "[the state archives]: where older records are kept, and from what year"],
    ),
    dict(
        slug="unemployment-claim", interaction="apply", risk="high",
        name="File a claim for unemployment insurance",
        description="Find out how to file a first claim for unemployment insurance, and what you'll need.",
        agency="[AGENCY: the state's unemployment insurance division]",
        life_events=["WOR"], federal_life_experiences=["Facing a Financial Shock"],
        assistance_listings=[{"number": "17.225", "program": "Unemployment Insurance", "agency": "Department of Labor"}],
        guide="""# Filing a claim for unemployment insurance in [STATE]: a plain-language summary

BLUEPRINT. A state-neutral starting point written by dotmind. Replace every [BRACKETED] part with the
state's own facts, and have the agency check it, before any use.

[AGENCY] pays unemployment benefits to people who are out of work through no fault of their own. File
your claim as soon as you can after you stop working.

To get benefits you must generally be out of work through no fault of your own, able and available to
work, and looking for work. Whether you qualify also depends on what you were paid in the base period.
Staff decide every claim.

Have these ready: details of your work and pay in the last 18 months, such as check stubs or W-2 forms,
and details of any work in another state, for the federal government or in the military.

You can file online at [WEBSITE], by phone at [PHONE], or at [OFFICES].

After you file, you'll get a letter showing your wages and your weekly benefit amount. Then you ask for
benefits each week.

If you disagree with a decision, you can appeal within [APPEAL DEADLINE]. Keep filing weekly claims
while you wait.
""",
        requirements=[("REQ-NO-FAULT", "Out of work through no fault of your own", [("EV-SEPARATION", "What happened when the job ended")]),
                      ("REQ-WAGES", "Enough wages in the base period", [("EV-STUBS", "Check stubs or W-2 forms"),
                                                                         ("EV-OTHER-WAGES", "Details of work in another state, federal or military work")]),
                      ("REQ-AVAILABLE", "Able and available to work, and looking", [("EV-WORK-SEARCH", "A record of your work search")])],
        outputs=[("OUT-DETERMINATION", "A letter showing wages and the weekly benefit amount"), ("OUT-DECISION", "A decision on the claim")],
        costs=[("COST-NONE", "No fee to file")],
        rules=[("R-NO-FAULT", "Benefits are for people out of work through no fault of their own; staff decide.", "REQ-NO-FAULT"),
               ("R-WAGES", "Whether someone qualifies depends on base-period wages; staff decide.", "REQ-WAGES"),
               ("R-APPEAL", "Anyone can appeal a decision within [APPEAL DEADLINE]."),
               ("R-NO-SSN", "Agents never ask for a Social Security number; it goes only into the state's own claim system.")],
        decisions=["Whether a claim is approved, and the benefit amount", "Whether someone is able, available and looking for work",
                   "Overpayments and penalties", "Every message that tells a resident about their claim"],
        fill_in=COMMON_FILL + ["[APPEAL DEADLINE]"],
    ),
    dict(
        slug="vehicle-registration-renewal", interaction="renew", risk="low",
        name="Renew a vehicle registration",
        description="Find out how to renew a vehicle registration, whether you need an inspection, and what to bring.",
        agency="[AGENCY: the state's motor vehicle agency]",
        life_events=[],
        guide="""# Renewing a vehicle registration in [STATE]: a plain-language summary

BLUEPRINT. A state-neutral starting point written by dotmind. Replace every [BRACKETED] part with the
state's own facts, and have the agency check it, before any use.

You can renew a vehicle registration up to [RENEWAL WINDOW] before it expires.

[INSPECTION RULE: which vehicles need an inspection or emissions test before renewal, and where.]

To renew you need valid insurance [and anything else the state requires]. In person, bring your driver
license, current registration card, insurance card and a way to pay.

Registration costs [FEE]. Renewing late may add [LATE FEE].

You can renew online at [WEBSITE], by mail, or at [OFFICES]. To talk to a person, call [PHONE].
""",
        requirements=[("REQ-INSURANCE", "Valid insurance", [("EV-INSURANCE", "Your insurance card")]),
                      ("REQ-INSPECTION", "An inspection, where the state requires one", [("EV-INSPECTION", "A passing inspection")])],
        outputs=[("OUT-REG", "A renewed registration card and sticker")],
        costs=[("COST-REG", "Registration: [FEE]"), ("COST-LATE", "Late renewal: [LATE FEE]")],
        rules=[("R-WINDOW", "Registrations can be renewed up to [RENEWAL WINDOW] before they expire.", "REQ-INSURANCE"),
               ("R-INSPECTION", "[INSPECTION RULE]", "REQ-INSPECTION")],
        decisions=["Whether a vehicle passes inspection", "Refunds, waivers and fee questions", "Every message about a registration problem"],
        fill_in=COMMON_FILL + ["[FEE]", "[LATE FEE]", "[RENEWAL WINDOW]", "[INSPECTION RULE]"],
        pay=True,
    ),
    dict(
        slug="public-records-request", interaction="request", risk="low",
        name="Ask for public records",
        description="Find out how to ask a state agency for public records under the state's public records law.",
        agency="[AGENCY: state agencies, under the state's public records law]",
        life_events=[],
        guide="""# Asking for public records in [STATE]: a plain-language summary

BLUEPRINT. A state-neutral starting point written by dotmind. Replace every [BRACKETED] part with the
state's own facts, and have the agency check it, before any use.

[LAW] lets you ask state agencies for public records. [HOW TO ASK: in writing, by form, by email.]

Say which records you want as clearly as you can: the kind of record, dates, who the records are
between, and the subject. The agency may ask you for more detail.

The agency must respond within [RESPONSE TIME]: by giving you the records, refusing with reasons, or
telling you it needs more time.

Copies may cost [FEES]. The agency may ask you to pay before it sends the records.

If you think an agency has broken the law, you can [HOW TO CHALLENGE]. Each agency has a records
contact, listed at [WEBSITE]; they decide your request.
""",
        requirements=[("REQ-REQUEST", "A request that says which records", [("EV-DETAIL", "A description of the records: kind, dates, people, subject")])],
        outputs=[("OUT-RESPONSE", "Records, a refusal with reasons, or a time estimate")],
        costs=[("COST-COPIES", "Copy fees: [FEES]")],
        rules=[("R-HOW", "[HOW TO ASK]", "REQ-REQUEST"), ("R-TIME", "The agency responds within [RESPONSE TIME].")],
        decisions=["What records are released or withheld, and why", "Fees and whether to waive them", "Extensions of time",
                   "Every message about a request"],
        fill_in=COMMON_FILL + ["[HOW TO ASK]", "[RESPONSE TIME]", "[FEES]", "[HOW TO CHALLENGE]"],
        pay=True,
    ),
    dict(
        slug="child-care-complaint", interaction="report", risk="high",
        name="Make a complaint about a child care provider",
        description="Tell the state's child care licensing office if you think a licensed provider isn't following the rules.",
        agency="[AGENCY: the state's child care licensing office]",
        life_events=["BIR"],
        guide="""# Making a complaint about a child care provider in [STATE]: a plain-language summary

BLUEPRINT. A state-neutral starting point written by dotmind. Replace every [BRACKETED] part with the
state's own facts, and have the agency check it, before any use.

If a child is in danger right now, call 911. If you think a child is being abused or neglected, call
[ABUSE LINE], the state's child abuse report line. Do this first, even if you also make a complaint here.

[AGENCY] licenses child care centers and family child care homes. You can tell them if you think a
provider isn't following the licensing rules, for example too many children for the staff, unsafe rooms
or missing supervision. They don't handle money disagreements or personal disputes with a provider.

You can make a complaint by phone at [PHONE] or online at [WEBSITE].

Staff look into complaints about the licensing rules, may make an unannounced visit, and write up what
they find. Staff decide what happens with each complaint.
""",
        requirements=[("REQ-PROVIDER", "Which provider, and what happened", [("EV-PROVIDER", "The provider's name and address"),
                                                                              ("EV-WHAT", "What happened, and when")])],
        outputs=[("OUT-REFERENCE", "A complaint reference number"), ("OUT-FINDINGS", "Written results, once staff have looked into it")],
        costs=[("COST-NONE", "No fee to make a complaint")],
        rules=[("R-SAFETY", "Anyone describing danger to a child is told to call 911, and anyone describing abuse or neglect is given [ABUSE LINE]; a person is alerted either way."),
               ("R-SCOPE", "The licensing office looks into possible breaches of licensing rules, not money disagreements or personal disputes."),
               ("R-DETAILS", "A complaint needs the provider and what happened; anything missing can follow later.", "REQ-PROVIDER")],
        decisions=["Whether and how a complaint is investigated", "Whether a provider broke a licensing rule",
                   "Passing a complaint to child protective services", "Every message that tells a resident what was found"],
        fill_in=COMMON_FILL + ["[ABUSE LINE]"],
    ),
]


def charter(b):
    rules = [{"id": r[0], "text": r[1], **({"requirement": r[2]} if len(r) > 2 else {})} for r in b["rules"]]
    ids = [r["id"] for r in rules]
    doc = {
        "spec": "common-agent-roles/0.6",
        "id": f"blueprint-{b['slug']}", "name": b["name"], "interaction": b["interaction"], "description": b["description"],
        "illustrative": True,
        "signoff": {
            "owner": "[OWNER: the agency official who signs off this service]",
            "decisions_only_a_person_makes": b["decisions"],
            "ai_disclosure": "You're using an automated assistant. It can explain how this works and take your request, but staff decide.",
            "non_digital_routes": ["Call [PHONE] to talk to a person", "Visit [OFFICES]"],
            "how_to_challenge": "If you disagree with what was decided, reply or call us. Someone who didn't make the first decision looks at it again.",
            "pause": {"who_can_pause": "[OWNER] or the agency's AI lead",
                      "fallback_message": "Our online assistant isn't available. You can still use [WEBSITE], or call [PHONE]."},
        },
        "service": {
            "competent_authority": [{"name": b["agency"], "area": "[STATE]"}],
            "area": ["[STATE]"],
            **({"assistance_listings": b["assistance_listings"]} if b.get("assistance_listings") else {}),
            **({"federal_life_experiences": b["federal_life_experiences"]} if b.get("federal_life_experiences") else {}),
            **({"life_events": b["life_events"]} if b["life_events"] else {}),
            "requirements": [{"id": r[0], "name": r[1], "evidence": [{"id": e[0], "name": e[1]} for e in r[2]]} for r in b["requirements"]],
            "outputs": [{"id": o[0], "name": o[1]} for o in b["outputs"]],
            "costs": [{"id": c[0], "description": c[1]} for c in b["costs"]],
            "channels": [{"id": "CH-ONLINE", "type": "online", "description": "[WEBSITE]"},
                         {"id": "CH-PHONE", "type": "phone", "description": "[PHONE]"},
                         {"id": "CH-OFFICE", "type": "in_person", "description": "[OFFICES]"}],
            "legal_sources": ["law"],
        },
        "sources": [{"id": "guide", "title": f"{b['name']}: plain-language summary (blueprint)", "path": "sources/guide.md"},
                    {"id": "law", "title": "[LAW: the state law or regulation that governs this service]",
                     "text": "[A one-line summary of what the law sets out, with a link to the law itself.]"}],
        "rules": rules,
        "queues": [{"id": "standard", "name": "Requests to handle"}, {"id": "needs_help", "name": "A person picks this up"}],
        "default_queue": "needs_help",
        "messages": [{"id": "received", "text": "Thanks, we've got your message. Your reference number is {case_number}. Staff will follow up."},
                     {"id": "update", "staff_only": True, "text": "Update on {case_number}: {outcome}. {reasons}"}],
    }
    if b.get("pay"):
        doc["payments"] = {"where_to_pay": "[WHERE TO PAY: the agency's own payment page or office]"}
    doc["roles"] = {
        "guide": {"does": "Explains the service from the sources; offers a phone number or office whenever someone wants a person.", "uses": ["guide"] + ids,
                  "person_decides": "The resident decides whether and how to go ahead."},
        "collect": {"does": "Takes the request and anything the resident wants to send, and says what's still needed.", "uses": ["guide"],
                    "person_decides": "The resident chooses what to send. Nothing is refused; items can follow later."},
        "verify": {"does": "Nothing automated until the agency adds checks; staff check everything.", "uses": ids[:2],
                   "person_decides": "Staff decide."},
        "route": {"does": "Sends every case to a person.", "uses": [], "person_decides": "Staff can move any case."},
        "prepare": {"does": "Writes a short summary for staff.", "uses": ids[:2], "person_decides": "Staff decide."},
        "communicate": {"does": "Confirms it was received.", "uses": [], "person_decides": "Staff approve every message."},
        "learn": {"does": "Tracks how long cases wait and whether that differs by language or channel.",
                  "person_decides": "[OWNER] decides what to change."},
    }
    doc["measures"] = [{"id": "time_to_decision", "max_gap": 2, "group_by": ["language", "channel"], "reviewer": "[OWNER], monthly"}]
    doc["governance"] = {
        "risk": {"tier": b["risk"], "reason": "[Why this tier, in the agency's words]", "opting_out": "Call [PHONE] or visit [OFFICES]; the agents aren't involved."},
        "impact_assessment": "[Link to the agency's impact assessment]",
        "incidents": {"report_to": "[OWNER] and the agency's AI lead", "within": "24 hours",
                      "residents_told": "Staff contact anyone affected, in their language."},
        "records": {"cases_kept_for": "[The agency's records schedule]", "audit_kept_for": "At least as long as the cases"},
        "privacy": {"data_collected": ["Name and contact details", "The request"],
                    "shared_with": ["Nobody outside the agency, except the AI model provider under contract"]},
        "accessibility": "WCAG 2.1 Level AA for every resident-facing page and app",
    }
    doc["x-blueprint"] = {"fill_in": b["fill_in"],
                          "note": "Replace every [BRACKETED] part with the state's own facts, set illustrative to false only once the agency has signed off."}
    return doc


def main():
    for b in BLUEPRINTS:
        d = ROOT / b["slug"]
        (d / "sources").mkdir(parents=True, exist_ok=True)
        (d / "sources" / "guide.md").write_text(b["guide"], encoding="utf-8")
        doc = charter(b)
        head = (f"# {b['name']}: a BLUEPRINT for an AI Service Charter (Common Agent Roles 0.6).\n"
                f"# State-neutral. Written by dotmind. Every [BRACKETED] part is for the state to fill in;\n"
                f"# x-blueprint.fill_in lists them. Not for use until the agency has checked and signed it off.\n\n")
        parts = [yaml.dump({k: v}, Dumper=Dumper, sort_keys=False, allow_unicode=True, width=10000) for k, v in doc.items()]
        (d / "charter.yaml").write_text(head + "".join(p if i < 6 else "\n" + p for i, p in enumerate(parts)), encoding="utf-8")
        print("wrote", d.relative_to(ROOT.parent))


if __name__ == "__main__":
    main()
