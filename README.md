# Cloud Arch Riskmap

**A quick, rule-of-thumb risk check for cloud architectures, using AWS Well-Architected lens questions.**

Pick what you're building, answer the questions that apply, and get a risk summary, the
*compound* risks where gaps line up across domains, and a roadmap of fixes. It runs entirely
in your browser: no sign-up, no backend, no AI.

[![Open the app](https://img.shields.io/badge/open%20the%20app-shmouses.github.io%2Fcloud--arch--riskmap-2f5d8a)](https://shmouses.github.io/cloud-arch-riskmap/)
![No sign-up](https://img.shields.io/badge/sign--up-none-2e6b3a)
![Runs in your browser](https://img.shields.io/badge/data-stays%20in%20your%20browser-2e6b3a)
![License: MIT](https://img.shields.io/badge/license-MIT-6b6b66)

<p align="center">
  <img src="docs/report.png" width="720" alt="Report page: risk counts and a risk bar for each lens, from an example review">
</p>

> **Unofficial.** Cloud Arch Riskmap is not an AWS product and is not the AWS Well-Architected Tool.
> It is a self-assessment based only on your answers. It is not a compliance, GxP, privacy,
> security or regulatory assessment, and its output is not validation evidence.

---

## Why it exists

A full Well-Architected review is thorough, and it is also a meeting, a console and a lot of
questions. Most teams first need something lighter: *which questions matter for this workload,
and where are we obviously exposed?*

Real workloads also mix domains. A GenAI agent for clinical research is a life sciences system,
a generative AI system and an agentic system at once. Each AWS lens covers its own domain well,
but nothing tells you when a weakness in one domain makes a weakness in another worse. That is
the gap this tool tries to fill: a fast first pass, with compound risks made visible.

## What you get

| | |
|---|---|
| **The right questions** | 20 AWS lenses (732 questions). Each workload type you pick adds one lens. |
| **Less noise** | 12 optional yes/no scoping questions skip questions that clearly don't apply, and show you exactly which ones. |
| **AWS's own scoring** | Every answer is scored with the risk rules in the AWS lens files: high, medium or no risk. |
| **Compound risks** | Gaps that line up across lenses are flagged, with the questions behind each flag. |
| **A plan** | Untaken best practices become a Now / Next / Later roadmap with owners and effort, exported as Markdown or CSV. |
| **Progress over time** | Save dated snapshots and compare what improved and what got worse. |

## How it works

```mermaid
flowchart LR
  A["1. Pick workload types<br/>(one lens each)"] --> B["2. Optional scoping<br/>(skip what doesn't apply)"]
  B --> C["3. Answer questions<br/>(by pillar, across lenses)"]
  C --> D["AWS risk rules<br/>score each answer"]
  D --> E["Report: risk by lens<br/>and by pillar"]
  D --> F["Compound risks<br/>(gaps that line up)"]
  E --> G["Roadmap<br/>Now / Next / Later"]
  F --> G
```

| 1 · Choose | 2 · Review | 3 · Compound risks | 4 · Roadmap |
|---|---|---|---|
| <img src="docs/choose.png" width="200" alt="Choosing workload types"> | <img src="docs/review.png" width="200" alt="Answering questions by pillar"> | <img src="docs/compound.png" width="200" alt="Theme-by-lens grid showing where gaps line up"> | <img src="docs/roadmap.png" width="200" alt="Roadmap with Now, Next and Later"> |

*Screenshots show an example review with made-up answers.*

## A worked example

Say you are building a **GenAI agent that helps scientists search clinical literature** in a
GxP-regulated setting.

1. Pick **Life sciences (GxP-regulated)**, **Generative AI app** and **AI agents**: three lenses, 125 questions.
2. Scoping: answer "No" to *several agents working together*, and the three multi-agent questions are marked out of scope.
3. Answer the rest by pillar. Security, for example, covers all three lenses on one screen.
4. Suppose two answers show gaps: separation of duties in the Life Sciences lens
   (*"How do you accommodate separation of duties as part of your identity and access…"*) and agent permissions in the
   Agentic AI lens (*"How do you manage agent identities, permissions, and prevent privilege…"*).
   Each is a risk on its own. Together they trigger compound rule **C3: Agents may hold more access than
   separation of duties allows**, because an agent could perform steps that should need different people.
5. Both gaps land in **Now** on the roadmap, tagged with C3, and the export lists the AWS guidance for each missing practice.

## Compound risks

Two layers, both written for this tool (not by AWS). Neither one changes AWS's risk counts.

**1. Specific combination rules.** Each rule needs certain lenses and two groups of questions.
It is flagged only when *every* group has a high or medium risk answer. "Possible" means one group
has gaps and the others aren't answered yet. If any group is fully answered with no gaps, it isn't
flagged. Some rules switch off when scoping says they don't apply (for example, not GxP-regulated).

| Rule | Lenses | Flags when gaps line up on… |
|---|---|---|
| C1 | Life Sciences + Generative AI | AI output could enter scientific or regulated data without enough checks |
| C2 | Life Sciences + Generative AI | Model and prompt changes may bypass controlled change management |
| C3 | Life Sciences + Agentic AI | Agents may hold more access than separation of duties allows |
| C4 | Life Sciences + Agentic AI or Generative AI | AI actions may not be attributable in an audit |
| C5 | Life Sciences + Agentic AI or Generative AI | Human oversight may not be built in where regulated decisions are made |
| C6 | Life Sciences + Generative AI, Agentic AI, Responsible AI or Machine Learning | No agreed evidence that the AI parts work as intended |
| C7 | Life Sciences + Generative AI or Agentic AI | Sensitive data could leak through prompts, retrieval or agent memory |
| C8 | Life Sciences + Agentic AI | Agent memory and state may sit outside data lifecycle controls |
| C9 | Generative AI + Agentic AI | Manipulated input could reach tools that take actions |
| C10 | Responsible AI + Generative AI or Agentic AI | Identified harms may not be backed by technical guardrails |

**2. The general theme check, for any combination.** Every question is tagged with cross-cutting
themes: access and permissions; data protection and privacy; data quality, integrity and lineage;
change, versions and release; monitoring, audit and logging; testing and validation; resilience and
recovery; vendors and dependencies; governance, compliance and human oversight; AI output safety and
manipulation; and cost control. A theme is flagged when two or more of your lenses have gaps in it.
So IoT plus Machine Learning, which has no specific rules, still gets checked.

Themes come from keyword rules on question titles, plus pillar rules and an exclusion list that was
reviewed by hand. Some questions may be missed or loosely grouped.

**No flag does not mean no risk.** Treat flags as prompts for a conversation with your security,
quality and regulatory teams.

## Who it's for

- **Tech leads building GenAI or agent systems in regulated industries** (life sciences, healthcare,
  finance), where compound risks across domains matter most.
- **Small teams and startups without an AWS architect**, who want a first pass before a launch or a security review.
- **Consultants and solution architects** preparing a workshop: pick lenses, scope fast, bring the roadmap CSV.
- **People studying for AWS certifications**, as a quick way to explore what each lens asks.

## Your data

There is no server. Answers are stored in your browser only and are never uploaded, so other
visitors never see them.

- By default, **each new tab starts fresh**, and answers clear when you close it.
- Turn on **Remember my answers on this device** to keep one review across tabs and visits. Every tab of
  that browser profile can then see it, so leave it off on shared computers.
- **Download answers** saves a JSON file you can load again later, or share with a colleague.

## Lenses included

| Group | Workload types (one lens each) |
|---|---|
| Industry | Life sciences (GxP-regulated or non-GxP) · Supply chain · Manufacturing / industrial data · Streaming media · Video ads · Games · Telco |
| AI and data | Generative AI app · AI agents · Machine learning · Responsible AI practices · Search (OpenSearch) |
| Data location | Data residency (hybrid / edge) · Digital sovereignty |
| Platform | Core Well-Architected Framework · Cloud foundations · HPC / large-scale compute · IoT · End-user computing · Microsoft workloads |

The lens files come from
[aws-samples/sample-well-architected-custom-lens](https://github.com/aws-samples/sample-well-architected-custom-lens).

## How the logic is sourced

| Part | Source | Can it change AWS risk levels? |
|---|---|---|
| Questions, best practices, risk rules | AWS lens files (unchanged) | n/a (they are the AWS risk levels) |
| Scoping questions | Written for this tool; hand-checked lists of question IDs | No; skipped questions show as "out of scope" |
| Compound rules and themes | Written for this tool | No; shown in their own section |

## Run it locally

Open `index.html` in a browser. That's it.

## Update the lenses

1. Copy the latest JSON files from
   [aws-samples/sample-well-architected-custom-lens](https://github.com/aws-samples/sample-well-architected-custom-lens)
   into `lenses/`.
2. Run `python3 build.py` (Python 3, no packages needed). It rebuilds `index.html` with the lens
   content inside, and stops with an error if any scoping list, theme exclusion or compound rule
   points at a question that no longer exists.

## Project layout

| File | What it is |
|---|---|
| `index.html` | The built app (one file, served by GitHub Pages) |
| `template.html` | App source: HTML, CSS and JavaScript |
| `build.py` | Workload chips, scoping questions, themes and compound rules, plus the build and its checks |
| `lenses/` | AWS lens JSON files (MIT No Attribution, see `NOTICE`) |
| `docs/` | README screenshots |

## Contributing

Corrections to the scoping lists, themes or compound rules are very welcome, especially from people
who work in the domains they cover. Open an issue or pull request that names the question IDs involved
and explains the reasoning. Please run `python3 build.py` before submitting so the checks pass.

## License

Code: MIT (see `LICENSE`). AWS lens content in `lenses/` and inside `index.html`: MIT No Attribution,
© Amazon.com, Inc. or its affiliates (see `NOTICE`). AWS and Well-Architected are trademarks of
Amazon.com, Inc. or its affiliates; their use here only describes the content this tool works with
and does not imply endorsement.

---

Built by [Shayan Mousavi](https://shmouses.github.io/). More tools, harnesses and writing on the site.
