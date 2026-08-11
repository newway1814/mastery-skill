# mastery

A Claude skill that makes you genuinely good at something, instead of someone who has read about it.

Ask a model to "explain transformers" and you get a beautiful explanation. You follow every sentence, feel the click of understanding, and can't reproduce any of it a week later. That's the **illusion of knowing** — you mistake the explanation's fluency for your own.

`mastery` inverts that. It diagnoses what you actually believe (including the things you believe confidently and wrongly), researches the topic against primary sources, then teaches through a Socratic, build-it-yourself loop where **you** do the cognitive work. Lessons render as **self-contained interactive HTML** where every answer is gated behind an attempt you have to commit first. Progress persists across sessions in a learning vault with spaced repetition, so it compounds instead of evaporating.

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

## The interactive pages

Lessons render as single self-contained HTML files — CSS and JS inlined, no server, no network, no build step. They work from `file://` and will still work in ten years.

The design constraint: **a page you can read straight through is a page that teaches recognition instead of recall.** So the components are gates, not decorations — the mechanism lives *inside* the reveal panel of a prediction you have to commit first.

| Component | What it forces |
| --- | --- |
| **predict** | Commit an answer + a confidence rating before anything unlocks. Confident-and-wrong auto-flags as a misconception |
| **quiz** | Every distractor is a real misconception with a "why that's tempting" explanation |
| **trace** | Step through execution one state change at a time |
| **estimate** | Guess the number before seeing it; scored by order of magnitude, because the ratio is the skill |
| **build** | The from-scratch task, with hints behind progressive disclosure and a "now read the real one" diff |
| **checkpoint** | The three-part mastery gate. Two of three shows as *not passed* |

Plus a **dashboard** generated from your map (states, prerequisite gating, progress) and a **flashcard reviewer** with keyboard grading. Answers persist in `localStorage`; both themes; no horizontal scroll on mobile.

`assets/example-lesson.html` is a complete worked lesson using every component.

## The vault

```
~/.claude/mastery/<topic>/
├── profile.md      # target, diagnosed level, calibration, how you learn
├── map.md          # concept dependency graph + mastery state per node
├── cards.jsonl     # spaced-repetition queue (SM-2)
├── log.md          # session log
├── notes/          # YOUR explanation of each concept, corrected inline
└── pages/          # generated interactive HTML
```

Markdown is machine state (cheap for the tutor to read each session); HTML is your interface, generated from it. One direction only, so nothing drifts.

Notes are written by you and corrected by the tutor, not authored for you — a note you didn't write is one you never encoded.

Two stdlib-only scripts:

```bash
python scripts/mastery.py  topics
python scripts/mastery.py  status --topic distributed-systems
python scripts/mastery.py  grade  --topic distributed-systems --batch "a3f2=4 5735=2"

python scripts/render.py   dash   --topic distributed-systems --open
python scripts/render.py   review --topic distributed-systems --open
```

The reviewer deliberately doesn't write to `cards.jsonl` — it hands back a paste string. The scheduler on disk stays the only writer, so the schedule can't fork across machines or stale tabs.

Set `MASTERY_VAULT` or a `vault_root:` line in `~/.claude/mastery/config.md` to relocate the vault.

## Layout

```
mastery/
├── SKILL.md                      # the loop
├── assets/
│   ├── runtime.css               # the page design system, light + dark
│   ├── runtime.js                # the interaction gates
│   └── example-lesson.html       # worked lesson using every component
├── references/
│   ├── diagnosis.md              # probe types, L0–L5 rubric, calibration, misconception demolition
│   ├── pedagogy.md               # technique catalog, fading schedule, cognitive load
│   ├── pages.md                  # component library + authoring rules
│   ├── research.md               # source tiers, the expert-knowledge checklist
│   ├── tech-domains.md           # concept ladders + from-scratch builds for SWE / systems / ML / LLMs / frontend
│   └── vault.md                  # file formats, card design, the 0–5 grading scale
└── scripts/
    ├── mastery.py                # SM-2 scheduler + vault manager
    └── render.py                 # vault → self-contained interactive HTML
```

## Grounding

The method leans on findings that replicate: retrieval practice and the testing effect, spacing, interleaving, Bjork's desirable difficulties, self-explanation (Bisra et al. meta-analysis, ~0.55 SD), worked examples and the expertise reversal effect from cognitive load theory, Vygotsky's zone of proximal development with scaffolding and fading, Bloom's mastery learning, and Ericsson's deliberate practice.

The tier-3 list — rereading, highlighting, tutorial-watching, transcription note-taking, "learning styles" — is there because those are what most people actually do, and they're what the skill will talk you out of.

## License

MIT
