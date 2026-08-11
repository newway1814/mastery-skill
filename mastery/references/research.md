# Research

Phase 3. How to build a genuinely expert picture of a topic before teaching it.

## Contents

- [Why research at all](#why-research-at-all)
- [Source tiers](#source-tiers)
- [The expert-knowledge checklist](#the-expert-knowledge-checklist)
- [Search strategy](#search-strategy)
- [Parallelizing](#parallelizing)
- [Recency and staleness](#recency-and-staleness)
- [What to keep](#what-to-keep)

## Why research at all

The temptation is to skip this — the model already "knows" transformers, or Postgres, or Kubernetes. Skip it and you will teach a specific, predictable, low-quality version of the topic:

- **Stale.** Anything with a release cycle has moved. Framework APIs, model architectures, default configs, deprecations, best practices.
- **Blog-shaped.** Priors are weighted toward the most-written-about framing, which is the introductory one. You'll fluently reproduce the tutorial consensus, including its errors, because the errors were repeated too.
- **Missing the expert layer.** The tradeoffs, the quantities, the production failure modes, the history of what was tried and abandoned — this is thin in training data and thick in expertise. It is precisely the material that turns L2 into L4, and it's the part you're most likely to confabulate.

Confabulating a number or a failure mode is worse here than in most tasks, because the learner is going to *memorize* it. You're not answering a question; you're installing a belief they'll act on for years.

## Source tiers

Weight by tier. When tiers conflict, higher wins, and the conflict itself is worth teaching.

**Tier 1 — primary**
- The **source code** of the canonical implementation. The final authority on how anything actually works. Read the implementation, not the README.
- Specs and standards: RFCs, W3C/WHATWG, language standards, POSIX.
- Original papers, and their errata. For AI/ML, arXiv plus the reference implementation.
- Official documentation, especially the changelog, the "limitations" section, and the migration guides.
- Public postmortems and incident reports. Nothing else concentrates failure-mode knowledge this well.

**Tier 2 — expert secondary**
- Design docs, RFC/PEP-style proposals, and their *rejected* alternatives. The rejection rationale is often the single most valuable artifact for teaching a design space.
- Engineering blogs from teams operating the thing at scale.
- Conference talks by the implementers.
- Well-maintained benchmarks with published methodology.
- GitHub issues on the real repo — especially long ones. These are where the sharp edges live.

**Tier 3 — pedagogical**
- Textbooks and university courses. Good for structure and ordering; often behind on practice.
- Books by practitioners with real operating experience.
- Community wisdom (Stack Overflow, HN, subreddits) — useful for *what confuses people*, which is exactly the misconception list you need. Treat the answers as hypotheses, not facts.

**Tier 4 — treat as leads only**
- Content-marketing blog posts, "top 10 X" listicles, SEO tutorial farms, AI-generated summaries. High density of copied errors. Fine for discovering vocabulary and finding what to look up in Tier 1; never a citation.

Rule of thumb: **if a claim will become something the learner memorizes — a number, a guarantee, a failure mode, a "never do X" — it needs Tier 1 or 2.**

## The expert-knowledge checklist

The thing to actually extract. Beginners have the first item. Experts have all of them, and the gap is where the teaching value is.

1. **The mechanism.** How it actually works underneath, at one level below where the learner currently thinks. Not the metaphor — the mechanism.
2. **The problem it replaced.** What was painful before this existed? Nothing is designed in a vacuum, and a concept whose motivating pain you can't state is a concept you can't teach well.
3. **The design space.** What were the alternatives, and why did this one win? Where the alternatives are still alive, what's the real dividing line? This is the single biggest L3→L4 lever, and it's what "it depends" means when an expert says it.
4. **The quantities.** Real numbers experts reason from: latencies, throughputs, memory footprints, cost per unit, typical scale boundaries. Experts estimate before they measure; that ability is entirely made of memorized magnitudes.
5. **The failure modes.** How it breaks in production, what the symptom looks like from outside, and why the symptom is misleading. Postmortems and issue trackers, not docs.
6. **Where the abstraction leaks.** Every abstraction has a boundary where you must understand the layer below. Knowing exactly where is a defining property of L4+.
7. **The misconceptions.** What do competent people reliably get wrong about this? Find these in Stack Overflow questions, issue-tracker confusion, and the FAQ sections that exist because everyone asks.
8. **The frontier.** Open problems, active debates, what's changing. Sets up L5 and prevents teaching a settled story about an unsettled thing.

Items 3, 4, 5, and 7 are the ones you're most likely to be missing and most likely to invent. Prioritize them.

## Search strategy

Aim searches at the checklist rather than at the topic:

| Want | Search shape |
| --- | --- |
| Design space | `<topic> vs <alternative> tradeoffs`, `why not <alternative>`, `<topic> design rationale`, `<topic> RFC rejected` |
| Quantities | `<topic> benchmark methodology`, `<topic> latency numbers`, `<topic> at scale` |
| Failure modes | `<topic> postmortem`, `<topic> outage`, `<topic> gotchas production`, `<topic> footgun` |
| Misconceptions | `<topic> common mistakes`, `<topic> misconception`, `why does <topic> not <expected behavior>` |
| Frontier | `<topic> 2026`, `<topic> limitations`, `<topic> future work`, recent conference talks |
| Mechanism | the source repo; `<topic> internals`, `<topic> implementation deep dive` |

Two habits that pay:

- **Search for the criticism.** `<topic> considered harmful`, `problems with <topic>`, `we migrated off <topic>`. Critics articulate the failure modes that advocates omit, and the honest middle is usually the truth.
- **Find who to trust.** Most fields have a handful of people who write the definitive material. Identify them early; their back catalog is worth more than twenty search results.

## Parallelizing

Research is embarrassingly parallel. Fire independent searches in one turn rather than serially.

For a broad topic where the user has asked for real depth, spawning 2–3 research subagents on separate axes (mechanism / design space / failure modes) is reasonable and fast. Give each one the learner's diagnosed level and specific gaps, or you'll get three general surveys.

Don't do this for a quick question or a narrow node. The cost isn't worth it and it delays the actual teaching, which is where the value is.

## Recency and staleness

Check the date on everything, and check it against the topic's clock speed:

- **Fast (months):** AI/ML tooling, LLM APIs and model capabilities, JS frameworks, cloud service features. Anything over ~12 months is suspect; verify against current docs before teaching it.
- **Medium (years):** language features, database engines, container orchestration, infra practice.
- **Slow (decades):** algorithms, data structures, OS and network fundamentals, distributed-systems theory, math. Old sources are often the *best* sources here.

Version-pin anything version-dependent. "In PyTorch 2.x" or "since Postgres 16" is the difference between teaching a fact and teaching a landmine.

## What to keep

Don't dump research at the learner — that's reverting to content delivery, and it's the failure mode this whole skill exists to prevent. Research changes what *you* do:

- **Into `map.md`:** the concept graph and, per node, the misconception it attracts and the mastery test.
- **Into probes and problems:** the real failure modes become debugging exercises; the quantities become prediction questions; the design space becomes discrimination questions. This is the highest-value conversion — research should mostly become *questions*, not explanations.
- **Into cards:** the quantities, the discriminations, the failure signatures. Not trivia, not history for its own sake.
- **Into a short reading list:** 2–4 Tier 1/2 sources the learner should read *themselves*, with a specific reason each. A curated list of four beats a link dump of twenty, which they will not open.
