"""Bundle the lens JSON files into one static index.html.

Usage:  python3 build.py
Reads   lenses/*.json  (copied from aws-samples/sample-well-architected-custom-lens)
        template.html
Writes  index.html     (single file, ready for GitHub Pages)
"""
import json
import pathlib

ROOT = pathlib.Path(__file__).parent

# Workload chips on step 1. Each chip adds exactly one lens; unselecting it removes that lens.
# "group": chips in the same group can't both be selected (GxP vs non-GxP).
# "scope": answers a scoping question when the chip is picked.
USE_CASES = [
    {"section": "Industry", "label": "Life sciences (GxP-regulated)", "lens": "life-sciences-lens", "group": "ls", "scope": {"gxp": "yes"}},
    {"section": "Industry", "label": "Life sciences (non-GxP)", "lens": "life-sciences-lens", "group": "ls", "scope": {"gxp": "no"}},
    {"section": "Industry", "label": "Supply chain", "lens": "supply-chain-lens"},
    {"section": "Industry", "label": "Manufacturing / industrial data", "lens": "modern-industrial-data-technology-lens"},
    {"section": "Industry", "label": "Streaming media", "lens": "streaming-media-lens"},
    {"section": "Industry", "label": "Video ads", "lens": "video-streaming-advertising-lens"},
    {"section": "Industry", "label": "Games", "lens": "games-industry-lens"},
    {"section": "Industry", "label": "Telco", "lens": "telco-lens"},
    {"section": "AI and data", "label": "Generative AI app", "lens": "generative-ai-lens"},
    {"section": "AI and data", "label": "AI agents", "lens": "agentic-ai-lens"},
    {"section": "AI and data", "label": "Machine learning", "lens": "machine-learning-lens"},
    {"section": "AI and data", "label": "Responsible AI practices", "lens": "responsible-ai-lens"},
    {"section": "AI and data", "label": "Search (OpenSearch)", "lens": "amazon-opensearch-lens"},
    {"section": "Data location", "label": "Data residency (hybrid / edge)", "lens": "data-residency-hybrid-cloud-services-lens"},
    {"section": "Data location", "label": "Digital sovereignty", "lens": "digital-sovereignty-lens"},
    {"section": "Platform", "label": "Core Well-Architected Framework", "lens": "well-architected-framework"},
    {"section": "Platform", "label": "Cloud foundations", "lens": "cloud-foundations"},
    {"section": "Platform", "label": "HPC / large-scale compute", "lens": "high-performance-computing-lens"},
    {"section": "Platform", "label": "IoT", "lens": "iot-lens"},
    {"section": "Platform", "label": "End-user computing", "lens": "end-user-computing-lens"},
    {"section": "Platform", "label": "Microsoft workloads", "lens": "microsoft-workloads-lens"},
]
CORE = "well-architected-framework"

# Scoping questions. Answering "No" marks the listed questions as out of scope.
# A scoping question appears when any of its questions belongs to a lens in the review.
# Lists are hand-picked: only questions whose title is clearly about that topic.
# Questions that are broader (e.g. "research and clinical data") stay in.
SCOPES = [
    # Life Sciences
    {"id": "gxp", "ask": "Is this workload GxP-regulated (GMP, GLP or GCP rules apply)?",
     "reason": "not GxP-regulated", "ids": ["LSOPS05", "LSPERF07"]},
    {"id": "personal", "ask": "Does it process patient or other personal data?",
     "reason": "no patient or personal data", "ids": ["LSREL01"]},
    {"id": "lab", "ask": "Does it connect to lab instruments or on-site lab systems?",
     "reason": "no lab instruments or lab systems", "ids": ["LSREL02", "LSREL05", "LSREL11"]},
    {"id": "clinical", "ask": "Does it support clinical trials or clinical applications?",
     "reason": "not used for clinical trials or clinical apps",
     "ids": ["LSPERF04", "LSPERF08", "LSPERF13", "LSPERF15", "LSSUS05"]},
    {"id": "mfg", "ask": "Does it run in or feed manufacturing sites?",
     "reason": "no manufacturing", "ids": ["LSSUS04"]},
    {"id": "global", "ask": "Does it span several AWS Regions or sites?",
     "reason": "single Region and site", "ids": ["LSPERF13", "LSPERF14", "LSPERF17"]},
    {"id": "hpc", "ask": "Does it run genomics or molecular simulation compute?",
     "reason": "no genomics or molecular simulation", "ids": ["LSPERF01", "LSPERF06"]},
    # Generative AI
    {"id": "gencustom", "ask": "Do you train, fine-tune or otherwise customize foundation models?",
     "reason": "no model customization", "ids": ["GENREL06"]},
    {"id": "genrag", "ask": "Does it use retrieval (RAG) or a vector store?",
     "reason": "no retrieval or vector store", "ids": ["GENCOST04", "GENPERF04"]},
    {"id": "genagents", "ask": "Does the GenAI app run agent workflows (multi-step tool use)?",
     "reason": "no agent workflows", "ids": ["GENCOST05"]},
    # Agentic AI
    {"id": "multiagent", "ask": "Do several agents work together (multi-agent)?",
     "reason": "single agent only", "ids": ["AGENTSEC06", "AGENTREL04", "AGENTPERF05"]},
    {"id": "multitenant", "ask": "Does one agent service serve several teams or customers (multitenant)?",
     "reason": "not multitenant", "ids": ["AGENTPERF07"]},
]


# ---------------------------------------------------------------------------
# Cross-lens themes (used by the general compound-risk check)
# ---------------------------------------------------------------------------
# A question gets a theme when its TITLE matches the theme's pattern.
# Pillar rules come first:
#   - Cost Optimization pillar questions get only the "cost" theme.
#   - Sustainability and Performance Efficiency pillar questions get no theme
#     (they are about efficiency, not controls, and caused most false matches).
# THEME_EXCLUDE removes questions that matched a pattern but are off-topic.
# Every tagged question was reviewed by hand when this list was made.
THEMES = [
    ("access", "Access and permissions",
     r"\baccess\b|identit|permission|privilege|separation of duties|authori[sz]|authenticat"),
    ("privacy", "Data protection and privacy",
     r"privacy|encrypt|sensitive|anonymi|personal|\bpii\b|\bcpni\b|sovereign|residency|protect (your |customer )?(data|information)"),
    ("integrity", "Data quality, integrity and lineage",
     r"data quality|integrity|lineage|provenance|poison|dataset quality|data governance|entry errors|traceab"),
    ("change", "Change, versions and release",
     r"version|change management|changes|rollback|lifecycle|deploy|release(?! criteria)|configuration"),
    ("monitor", "Monitoring, audit and logging",
     r"monitor|observab|audit|repudiation|logging|\blogs?\b|detect|forensic"),
    ("testing", "Testing and validation",
     r"\btest|validat|evaluat|benchmark|verif|release criteria"),
    ("resilience", "Resilience and recovery",
     r"recover|resilien|fault|failure|disaster|availability|degradation|continuity|backup|retries|outage"),
    ("thirdparty", "Vendors and dependencies",
     r"vendor|third[- ]party|supplier|dependenc|partner outages|partner adapters|external interfaces"),
    ("oversight", "Governance, compliance and human oversight",
     r"oversight|governance|regulat|compliance|approval|human|accountab|goal alignment|excessive agency|rogue"),
    ("aisafety", "AI output safety and manipulation",
     r"harmful|biased|factually incorrect|output quality|inputs and outputs|secure system and user prompts|manipulat|goal alignment|excessive agency|poison|rogue"),
    ("cost", "Cost control", None),  # whole Cost Optimization pillar
]
THEME_EXCLUDE = {
    "access": ["DRHCSEC05", "DRHCSEC10", "DRHCREL03", "DRHCREL05", "EUCSEC08", "EUCSEC12", "SMSEC03", "SMSEC06"],
    "privacy": ["DRHCOPS02", "DRHCOPS04", "DSREL01", "ADVREL02", "ADVREL07"],
    "integrity": ["TELCOSEC02", "SCSEC12"],
    "change": ["AGENTREL03", "EUCOPS07", "IOTSEC07", "IOTSEC08", "LSOPS02", "LSREL07", "RAIUC04", "RAISP04",
               "ADVREL03", "GAMESEC10"],
    "monitor": ["SCREL05", "GAMESEC05"],
    "testing": ["IOTSEC05", "TELCOOPS04", "IOTOPS01", "HPCOPS06", "SCOPS10", "LSOPS03", "RAIDP01", "RAISP01",
                "RAISP02", "RAISP03", "RAIMON01", "ADVREL08"],
    "resilience": ["EUCOPS14", "TELCOOPS06"],
    "oversight": ["MSFTSEC02", "MIDASEC02", "LSREL01"],
}

# ---------------------------------------------------------------------------
# Specific combination rules (written for Cloud Arch Riskmap; not AWS content)
# ---------------------------------------------------------------------------
# needs:    every lens listed must be in the review
# needsAny: at least one of these lenses must be in the review
# groups:   the rule is flagged only when EVERY group has at least one
#           high or medium risk question among the lenses in the review
# scopeOff: the rule is switched off if that scoping question is answered "No"
LS, GEN, AG, RAI, ML = "life-sciences-lens", "generative-ai-lens", "agentic-ai-lens", "responsible-ai-lens", "machine-learning-lens"
COMBOS = [
    {"id": "C1", "needs": [LS, GEN], "title": "AI output could enter scientific or regulated data without enough checks",
     "why": "Life Sciences answers show gaps in data quality or integrity controls, and GenAI answers show gaps in "
            "controlling wrong or harmful output. Together, an incorrect AI answer meets fewer checks before it is stored or used.",
     "groups": [["Data quality and integrity", ["LSOPS06", "LSREL07", "LSOPS05"]],
                ["AI output quality", ["GENSEC02", "GENOPS01"]]]},
    {"id": "C2", "needs": [LS, GEN], "scopeOff": "gxp", "title": "Model and prompt changes may bypass controlled change management",
     "why": "Life Sciences answers show gaps in change control or IT quality oversight, and GenAI answers show gaps in "
            "versioning and tracing models and prompts. A prompt edit or model swap can then change system behaviour without a controlled record.",
     "groups": [["Change control and quality oversight", ["LSREL09", "LSOPS04", "LSOPS09"]],
                ["Model and prompt versioning", ["GENREL04", "GENOPS03", "GENOPS04"]]]},
    {"id": "C3", "needs": [LS, AG], "scopeOff": "gxp", "title": "Agents may hold more access than separation of duties allows",
     "why": "Life Sciences answers show gaps in separation of duties, and Agentic AI answers show gaps in agent identity, "
            "permissions or tool control. An agent can then perform steps that should need different people or roles.",
     "groups": [["Separation of duties", ["LSSEC01"]],
                ["Agent permissions and tools", ["AGENTSEC03", "AGENTSEC02"]]]},
    {"id": "C4", "needs": [LS], "needsAny": [AG, GEN], "scopeOff": "gxp", "title": "AI actions may not be attributable in an audit",
     "why": "Life Sciences answers show gaps in audit readiness, lineage or auditable isolation, and the AI lens answers show "
            "gaps in logging and observability. It may then be hard to show who or what changed data, and why.",
     "groups": [["Audit readiness and lineage", ["LSOPS08", "LSOPS09", "LSOPS07"]],
                ["AI logging and observability", ["AGENTSEC05", "AGENTOPS05", "GENSEC03"]]]},
    {"id": "C5", "needs": [LS], "needsAny": [AG, GEN], "scopeOff": "gxp", "title": "Human oversight may not be built in where regulated decisions are made",
     "why": "Life Sciences answers show gaps in regulatory or quality oversight, and the AI lens answers show gaps in limiting "
            "AI autonomy or protecting human oversight. Decisions that need a qualified person may be made or shaped by AI without one.",
     "groups": [["Regulatory and quality oversight", ["LSOPS02", "LSOPS04"]],
                ["AI autonomy limits and human oversight", ["AGENTSEC07", "AGENTSEC04", "GENSEC05"]]]},
    {"id": "C6", "needs": [LS], "needsAny": [GEN, AG, RAI, ML], "scopeOff": "gxp", "title": "No agreed evidence that the AI parts work as intended",
     "why": "Life Sciences answers show gaps in verifying or testing the system against regulatory needs, and the AI lens answers "
            "show gaps in evaluation or release criteria. The workload may lack evidence that its AI parts meet the intended use.",
     "groups": [["Regulatory verification and testing", ["LSREL04", "LSREL10", "LSOPS04"]],
                ["AI evaluation and release criteria", ["GENPERF02", "GENOPS01", "AGENTOPS06", "RAIRC01", "RAIER01", "MLREL03"]]]},
    {"id": "C7", "needs": [LS], "needsAny": [GEN, AG], "scopeOff": "personal", "title": "Sensitive data could leak through prompts, retrieval or agent memory",
     "why": "Life Sciences answers show gaps in privacy or de-identification, and the AI lens answers show gaps in securing "
            "prompts, endpoints or agent memory. Sensitive data has more paths out and fewer controls on them.",
     "groups": [["Privacy and de-identification", ["LSSEC02", "LSREL01"]],
                ["Prompt, endpoint and memory security", ["GENSEC04", "GENSEC01", "AGENTSEC01"]]]},
    {"id": "C8", "needs": [LS, AG], "title": "Agent memory and state may sit outside data lifecycle controls",
     "why": "Life Sciences answers show gaps in data lifecycle or integrity design, and Agentic AI answers show gaps in securing or "
            "managing agent memory and state. Data held by agents may not follow your retention and integrity rules.",
     "groups": [["Data lifecycle and integrity", ["LSOPS10", "LSREL07"]],
                ["Agent memory and state", ["AGENTSEC01", "AGENTREL03"]]]},
    {"id": "C9", "needs": [GEN, AG], "title": "Manipulated input could reach tools that take actions",
     "why": "GenAI or Agentic AI answers show gaps in protecting prompts and inputs, and also gaps in limiting tools and "
            "autonomy. A manipulated prompt then has a clearer path to a real action.",
     "groups": [["Prompt and input protection", ["GENSEC04", "AGENTSEC08"]],
                ["Tool and autonomy limits", ["AGENTSEC02", "GENSEC05"]]]},
    {"id": "C10", "needs": [RAI], "needsAny": [GEN, AG], "title": "Identified harms may not be backed by technical guardrails",
     "why": "Responsible AI answers show gaps in identifying, assessing or mitigating harms, and the GenAI or Agentic AI answers "
            "show gaps in output and input controls. Harms may be neither fully understood nor technically blocked.",
     "groups": [["Harm identification and mitigation", ["RAIBR02", "RAIBR03", "RAIBR04"]],
                ["Output and input guardrails", ["GENSEC02", "AGENTSEC08"]]]},
]


def tag_themes(lenses):
    """Return {theme_id: [question ids]} using the pillar rules, patterns and exclusions above."""
    import re
    tags = {t[0]: [] for t in THEMES}
    for stem, lens in lenses.items():
        for p in lens["pillars"]:
            pname = p["name"].lower()
            for q in p["q"]:
                if "cost" in pname:
                    tags["cost"].append(q["id"])
                    continue
                if "sustainab" in pname or "performance" in pname:
                    continue
                for tid, _, rx in THEMES:
                    if rx and re.search(rx, q["t"], re.I) and q["id"] not in THEME_EXCLUDE.get(tid, []):
                        tags[tid].append(q["id"])
    return tags


def slim(lens):
    """Keep only the fields the app uses, with short keys, to shrink the page."""
    out = {"name": lens["name"], "description": lens.get("description", ""), "pillars": []}
    for p in lens["pillars"]:
        qs = []
        for q in p["questions"]:
            qs.append({
                "id": q["id"],
                "t": q["title"],
                "d": q.get("description", ""),
                "c": [{
                    "id": c["id"],
                    "t": c["title"],
                    "h": c.get("helpfulResource", {}).get("displayText", ""),
                    "u": (c.get("improvementPlan") or c.get("helpfulResource") or {}).get("url", ""),
                } for c in q["choices"]],
                "r": [[r["condition"], r["risk"]] for r in q.get("riskRules", [])],
            })
        out["pillars"].append({"id": p["id"], "name": p["name"], "q": qs})
    return out


def main():
    lenses = {}
    for f in sorted((ROOT / "lenses").glob("*.json")):
        lenses[f.stem] = slim(json.loads(f.read_text(encoding="utf-8")))
    # Fail loudly if a scoping list points at a question that no longer exists.
    owner = {q["id"]: stem for stem, lens in lenses.items() for p in lens["pillars"] for q in p["q"]}
    for sc in SCOPES:
        missing = set(sc["ids"]) - set(owner)
        if missing:
            raise SystemExit(f"Scope '{sc['id']}' lists unknown questions: {sorted(missing)}")
        sc["lenses"] = sorted({owner[i] for i in sc["ids"]})
    all_ids = {q["id"] for lens in lenses.values() for p in lens["pillars"] for q in p["q"]}
    for tid, ids in THEME_EXCLUDE.items():
        if set(ids) - all_ids:
            raise SystemExit(f"THEME_EXCLUDE '{tid}' lists unknown questions: {sorted(set(ids) - all_ids)}")
    for c in COMBOS:
        for stem in c["needs"] + c.get("needsAny", []):
            if stem not in lenses:
                raise SystemExit(f"Combo {c['id']} needs unknown lens {stem}")
        for label, ids in c["groups"]:
            if set(ids) - all_ids:
                raise SystemExit(f"Combo {c['id']} group '{label}' lists unknown questions: {sorted(set(ids) - all_ids)}")
        if c.get("scopeOff") and c["scopeOff"] not in {s["id"] for s in SCOPES}:
            raise SystemExit(f"Combo {c['id']} uses unknown scope {c['scopeOff']}")
    for u in USE_CASES:
        if u["lens"] not in lenses:
            raise SystemExit(f"Use case '{u['label']}' points at unknown lens {u['lens']}")
    missing_chip = set(lenses) - {u["lens"] for u in USE_CASES}
    if missing_chip:
        raise SystemExit(f"These lenses have no chip on step 1: {sorted(missing_chip)}")
    tags = tag_themes(lenses)
    themes = [{"id": tid, "name": name, "ids": tags[tid]} for tid, name, _ in THEMES]
    data = {"lenses": lenses, "useCases": USE_CASES, "core": CORE, "scopes": SCOPES,
            "themes": themes, "combos": COMBOS}
    for t in themes:
        print(f"  theme {t['id']:<11} {len(t['ids']):>3} questions")
    blob = json.dumps(data, separators=(",", ":"), ensure_ascii=False).replace("</", "<\\/")
    html = (ROOT / "template.html").read_text(encoding="utf-8").replace("/*__LENS_DATA__*/", blob)
    (ROOT / "index.html").write_text(html, encoding="utf-8")
    print(f"index.html written: {len(lenses)} lenses, {len(html) // 1024} KB")


if __name__ == "__main__":
    main()
