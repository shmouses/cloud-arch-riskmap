# Cloud Arch Riskmap

**A quick risk check for cloud architectures, using AWS Well-Architected lens questions.**

Cloud Arch Riskmap is a fast, rule-of-thumb starting point for spotting architecture risks in a
cloud workload. Pick what you're building, answer the AWS Well-Architected lens questions that apply, and get a risk summary,
compound risks across domains, and a roadmap, all in your browser.

**Try it:** https://shmouses.github.io/cloud-arch-riskmap/

> **Unofficial.** Cloud Arch Riskmap is not an AWS product and is not the AWS Well-Architected Tool.
> It is a self-assessment based only on your answers. It is not a compliance, GxP, privacy,
> security or regulatory assessment, and its output is not validation evidence.

## Who it's for

Engineers, tech leads and architects who want a quick first pass before a design review,
a launch or a deeper Well-Architected review, and who don't want to set up an AWS account
or a heavy tool just to see which questions matter.

## What it does

- **Pick your workload type.** Each choice adds one AWS lens (Life Sciences GxP or non-GxP,
  Generative AI, Agentic AI, Machine Learning, Responsible AI, IoT, Supply Chain and more, 20 in total).
- **Skip what doesn't apply.** Optional yes/no scoping questions (for example "Is it multi-agent?")
  hide only a short, hand-checked list of questions, and you can still answer them.
- **Answer the questions.** Review by pillar across all your lenses or one lens at a time,
  with AWS's own guidance a tap away.
- **See the risk.** Each answer is scored with the risk rules in AWS's lens files, the same
  way the AWS Well-Architected Tool scores custom lenses.
- **Spot compound risks.** When a workload spans several domains (for example life sciences
  plus GenAI agents), Cloud Arch Riskmap flags gaps that line up across lenses: 10 specific rules for
  known combinations, plus a general theme check that works for any combination.
- **Plan the fixes.** Untaken best practices become a Now / Next / Later roadmap with owners
  and effort, exported as Markdown or CSV (opens in Excel, Jira or Notion).
- **Track progress.** Save dated snapshots and compare what improved or got worse.

No sign-in, no backend, no AI. Answers stay in your browser and are never uploaded.

## How the logic works

| Part | Source | Can it change AWS risk levels? |
|---|---|---|
| Questions, best practices, risk rules | AWS lens files (unchanged) | n/a (they are the AWS risk levels) |
| Scoping questions | Written for Cloud Arch Riskmap, hand-checked lists of question IDs | No; skipped questions show as "out of scope" |
| Compound risk rules and themes | Written for Cloud Arch Riskmap | No; shown in their own section |

**Specific compound rules** are flagged only when every side of the rule has a high or medium
risk answer. "Possible" means one side has gaps and the other isn't answered yet. If any side
is fully answered with no gaps, the rule is not flagged. Rules currently cover Life Sciences
with GenAI, Agentic AI, Responsible AI or ML; GenAI with Agentic AI; and Responsible AI with
GenAI or Agentic AI.

**The general theme check** tags questions with cross-cutting themes (access, data integrity,
change control, monitoring, AI output safety and others) by keyword rules on their titles,
with a reviewed exclusion list. A theme is flagged when two or more selected lenses have gaps in it.

No flag does not mean no risk. Treat flags as prompts for discussion with your security,
quality and regulatory teams.

## Run it locally

Open `index.html` in a browser. That's it.

## Update the lenses

1. Copy the latest JSON files from
   [aws-samples/sample-well-architected-custom-lens](https://github.com/aws-samples/sample-well-architected-custom-lens)
   into `lenses/`.
2. Run `python3 build.py` (Python 3, no packages needed). It rebuilds `index.html` with the
   lens content inside, and stops with an error if any scoping list, theme exclusion or
   compound rule points at a question that no longer exists.

## Project layout

| File | What it is |
|---|---|
| `index.html` | The built app (one file, served by GitHub Pages) |
| `template.html` | App source: HTML, CSS and JavaScript |
| `build.py` | Workload chips, scoping questions, themes and compound rules, plus the build and checks |
| `lenses/` | AWS lens JSON files (MIT No Attribution, see `NOTICE`) |

## Contributing

Corrections to the scoping lists, themes or compound rules are very welcome, especially from
people who work in the domains they cover. Open an issue or pull request that names the
question IDs involved and explains the reasoning. Please run `python3 build.py` before
submitting so the checks pass.

## License

Cloud Arch Riskmap code: MIT (see `LICENSE`). AWS lens content in `lenses/` and inside `index.html`:
MIT No Attribution, © Amazon.com, Inc. or its affiliates (see `NOTICE`).
AWS and Well-Architected are trademarks of Amazon.com, Inc. or its affiliates; their use here
is only to describe the content this tool works with and does not imply endorsement.
