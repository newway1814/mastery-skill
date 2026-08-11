# mastery

A Claude skill that makes you genuinely good at something, instead of someone who has read about it.

Ask a model to "explain transformers" and you get a beautiful explanation. You follow every sentence, feel the click of understanding, and can't reproduce any of it a week later. That's the **illusion of knowing** — you mistake the explanation's fluency for your own.

`mastery` inverts that. It diagnoses what you actually believe (including the things you believe confidently and wrongly), researches the topic against primary sources, then teaches through a Socratic, build-it-yourself loop where **you** do the cognitive work. Progress persists across sessions in a learning vault with spaced repetition, so it compounds instead of evaporating.

Built for technical topics — software engineering, systems, AI/ML — though the method is domain-agnostic.

## Install

```bash
git clone https://github.com/newway1814/mastery-skill.git
cp -r mastery-skill/mastery ~/.claude/skills/
```

Then just ask: *"teach me distributed systems"*, *"I want to be an expert at PyTorch internals"*, *"quiz me on what I learned last week"*.

## How it works

| Phase | What happens |
| --- | --- |
| **0. Review** | Clears the spaced-repetition queue before any new material |
| **1. Scope** | Backward design — what should you be able to *do*, unaided, when this is done? |
| **2. Diagnose** | 4–6 probes with confidence tags. Finds gaps, and more importantly finds **confident misconceptions** |
| **3. Research** | Primary sources — papers, RFCs, implementation source. Extracts the design space, the quantities, the failure modes |
| **4. Map** | A concept *dependency graph* with a mastery test per node. Shows 3–5 frontier nodes, not a 40-item roadmap |
| **5. Teach** | Elicit → worked example (only if no schema) → fade the scaffold → build from scratch → break it on purpose |
| **6. Prove it** | A gate: explain it cold, do it unaided, transfer it to a novel context. All three, or the node stays `shaky` |
| **7. Close** | Update the map, add cards, *you* summarize, next frontier named |

## The design choices that matter

**It diagnoses instead of asking.** "What's your level?" produces noise — beginners overestimate, experts underestimate, and level was never the useful variable anyway. What matters is *which specific things you believe that are wrong*, since a confident misconception corrupts everything built on top of it. So it probes, tags each answer with your confidence, and treats confident-and-wrong as the top priority.

**It won't just tell you.** Almost every technique that works — retrieval practice, generation, interleaving, spacing — is a *desirable difficulty*: it makes the session feel harder and the outcome better. The comfort of the session is explicitly not what's being optimized.

**But it doesn't Socratic-question a novice into the ground.** Questioning someone about a concept they have no schema for is overload, not rigor. Below a certain level the skill leads with a fully worked example, then fades the scaffold as you produce correct work unaided — the expertise-reversal effect, handled explicitly.

**It builds instead of explains.** For technical topics the highest-leverage exercise available is: *write a bad 100-line version from scratch, then read the real one and account for every difference.* You can't write a scheduler without deciding what happens on the empty queue. The diff is a curriculum personalized to exactly what you missed.

**It won't flatter you.** False encouragement on a wrong answer certifies a misconception, and you have no way to detect it afterward. Corrections are straight and specific.

**Mastery is gated, not felt.** "Makes sense" is not evidence. Advancement needs an unaided reproduction plus transfer to a context you haven't seen.

## The vault

```
~/.claude/mastery/<topic>/
├── profile.md      # target, diagnosed level, calibration, how you learn
├── map.md          # concept dependency graph + mastery state per node
├── cards.jsonl     # spaced-repetition queue (SM-2)
├── log.md          # session log
└── notes/          # YOUR explanation of each concept, corrected inline
```

Notes are written by you and corrected by the tutor, not authored for you — a note you didn't write is one you never encoded.

`scripts/mastery.py` (stdlib only) owns all the scheduling:

```bash
python scripts/mastery.py topics
python scripts/mastery.py due    --topic distributed-systems
python scripts/mastery.py grade  --topic distributed-systems --id a3f2 --score 4
python scripts/mastery.py status --topic distributed-systems
```

Set `MASTERY_VAULT` or a `vault_root:` line in `~/.claude/mastery/config.md` to keep the vault in an Obsidian folder or a repo instead.

## Layout

```
mastery/
├── SKILL.md                      # the loop
├── references/
│   ├── diagnosis.md              # probe types, L0–L5 rubric, calibration, misconception demolition
│   ├── pedagogy.md               # technique catalog, fading schedule, cognitive load
│   ├── research.md               # source tiers, the expert-knowledge checklist
│   ├── tech-domains.md           # concept ladders + from-scratch builds for SWE / systems / ML / LLMs / frontend
│   └── vault.md                  # file formats, card design, the 0–5 grading scale
└── scripts/mastery.py            # SM-2 scheduler + vault manager
```

## Grounding

The method leans on findings that replicate: retrieval practice and the testing effect, spacing, interleaving, Bjork's desirable difficulties, self-explanation (Bisra et al. meta-analysis, ~0.55 SD), worked examples and the expertise reversal effect from cognitive load theory, Vygotsky's zone of proximal development with scaffolding and fading, Bloom's mastery learning, and Ericsson's deliberate practice.

The tier-3 list — rereading, highlighting, tutorial-watching, transcription note-taking, "learning styles" — is there because those are what most people actually do, and they're what the skill will talk you out of.

## License

MIT
