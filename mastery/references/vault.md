# Vault

File formats, templates, and the grading scale. Read before writing vault files for the first time.

## Contents

- [Layout](#layout)
- [config.md](#configmd)
- [profile.md](#profilemd)
- [map.md](#mapmd)
- [notes/<concept>.md](#notesconceptmd)
- [log.md](#logmd)
- [Cards](#cards)
- [The 0–5 grading scale](#the-05-grading-scale)
- [Using the script](#using-the-script)

## Layout

Default root `~/.claude/mastery/`, overridable in `config.md`. One directory per topic, slugged: `distributed-systems`, `react-hooks`, `pytorch-internals`.

```
~/.claude/mastery/
├── config.md
└── <topic-slug>/
    ├── profile.md
    ├── map.md
    ├── cards.jsonl
    ├── log.md
    ├── notes/<concept-slug>.md
    └── pages/                    # generated — see references/pages.md
        ├── index.html
        ├── review.html
        └── <concept-slug>.html
```

Two layers, on purpose. The markdown is **machine state** — what you read at the start of every session, so it must stay cheap. The HTML in `pages/` is the **learner's interface**, generated from that state by `scripts/render.py`. Generation only ever runs one direction, so there's a single source of truth and nothing can drift out of sync.

Keep the markdown small and skimmable. A 900-line `map.md` costs real context and gets skipped, which defeats the purpose. Prune aggressively — mastered nodes need one line, not a paragraph.

## config.md

Optional, learner-wide. Created on first use if the learner wants a non-default location.

```markdown
# Mastery config

vault_root: ~/Documents/obsidian/learning
default_session_length: 45min
```

## profile.md

Written in Phase 1, updated whenever something changes. One per topic.

```markdown
# Profile — Distributed Systems

## Target
Terminal behavior: implement Raft leader election + log replication from scratch,
and explain why a partition can't produce two committed leaders.
Why now: designing a multi-region service at work, Q4.
Budget: ~5 h/week, 3 month horizon.
Level target: L4 (designer — tradeoffs and when not to)

## Background
- 6 years backend, mostly Go. Strong on HTTP, gRPC, Postgres.
- Adjacent expertise to reuse: Git internals (content addressing, DAGs),
  Postgres MVCC (versioning, snapshot isolation).
- No formal CS background; algorithms learned on the job.

## Diagnosed (2026-08-11)
Overall L2, with an L3 pocket around Postgres transactions.
- Strong: HTTP semantics, retries, basic queueing.
- Gap: consensus (L0), vector clocks (L0), isolation levels beyond
  READ COMMITTED (L1).
- 🔴 Misconception: believes CAP means "choose two at design time".
  Confidence was high. Address before anything downstream.

## Calibration
Tends to overconfidence on things read about vs. built. Gate hard on
unaided production; verbal explanations run ahead of actual ability.

## Notes on how they learn
- Analogies to Git land instantly. Use them.
- Prefers writing code over reading it; lead with the build.
- Goes quiet when overloaded rather than saying so — watch for short replies.
```

The last two sections accumulate value over months and are the reason the vault exists. Add to them whenever you notice something.

## map.md

The dependency graph plus mastery state. Show the frontier in-session; keep the whole graph on disk.

States: `unknown` (never assessed) · `shaky` (attempted, gate failed) · `solid` (gate passed) · `mastered` (gate passed + survived a spaced review at ≥21 days).

```markdown
# Map — Distributed Systems

Frontier: failure-models, consistency-models, isolation-levels

## Nodes

### failure-models  [solid]
Prereqs: —
Unlocks: reason about what a "partition" actually is vs. a slow node.
Misconception: treats crash-stop and network-partition as the same failure.
Test: given a hung RPC, enumerate the causes that are indistinguishable
      from the caller's side.

### consistency-models  [shaky]
Prereqs: failure-models
Unlocks: place a system on the linearizable→eventual spectrum and say what
         the app must handle at each point.
Misconception: 🔴 "CAP = pick two". Also: eventual = eventually correct.
Test: given three read/write traces, label each with the strongest model
      it satisfies, unaided.
Note: gate failed 2026-08-11 — could define linearizability but couldn't
      apply it to a trace. Re-teach with traces, not definitions.

### isolation-levels  [unknown]
Prereqs: —
Unlocks: choose an isolation level from the anomalies the app can't tolerate.
Misconception: assumes the default is serializable.
Test: name the anomaly each level permits, then pick a level for a given
      invariant and defend it.

### raft-election  [unknown]
Prereqs: failure-models, consistency-models, leader-election-basics
Unlocks: THE TARGET.
Test: implement it; explain why two leaders can't both commit.

## Done
- failure-models (2026-08-11) — mastered
```

Rules that keep this useful: show 3–5 frontier nodes, never the whole list. Every node carries a *test*, or it can't be gated. Every node carries the misconception it attracts, or you'll teach past it.

## notes/&lt;concept&gt;.md

**Written by the learner, corrected by you.** This is not a stylistic preference — a note you authored is something they never encoded and will never reread. Their own wrong explanation, corrected, is worth ten of your correct ones.

```markdown
# Consistency models

*Written 2026-08-11 after the gate. Corrections marked ✎.*

Linearizability means every operation looks like it happened instantly at
some point between when I called it and when it returned. So if my write
returns and then you read, you must see my write.

✎ Correct, and note the strength of "must": this holds even if you read
  from a different replica. That's what makes it expensive.

Eventual consistency means the replicas agree eventually if writes stop.
It does NOT mean they agree on the *right* value — it means they converge.
Conflict resolution decides what they converge on, and last-write-wins can
silently drop my write.

✎ Exactly right, and this is the part most people miss.

CAP: partitions aren't a choice, they happen. During a partition you choose
availability or consistency. Outside a partition you can have both.

✎ Yes. The "pick two" framing you had before was the thing to unlearn —
  P isn't on the menu.

## Open
- Still fuzzy on causal consistency vs. sequential. Revisit.
```

The `## Open` section is valuable — it becomes next session's opening probe.

## log.md

Append-only, one block per session, newest at the bottom. Terse.

```markdown
## 2026-08-11 — 50min
Diagnosed (L2 overall). Found the CAP misconception, demolished it by having
them predict a partition scenario, then walking a real Jepsen trace.
Covered: failure-models (gate PASSED), consistency-models (gate FAILED —
definitions fine, application to traces not).
Cards added: 5. Reviews: n/a first session.
Next: re-teach consistency-models via traces. Then isolation-levels.
Observation: much stronger when writing code than reading prose. Lead with builds.
```

Write this even when the session was short. The "observation" line is where the tutoring gets better over time.

## Cards

`cards.jsonl` — one JSON object per line, managed by the script. Don't hand-edit unless fixing a typo.

```json
{"id":"a3f2","concept":"consistency-models","type":"discrimination","front":"During a network partition, what are you actually choosing between — and what are you NOT choosing?","back":"Availability vs. consistency. You are NOT choosing whether to tolerate partitions; they happen to you.","due":"2026-08-14","interval":3,"ease":2.5,"reps":1,"lapses":0,"created":"2026-08-11"}
```

**What deserves a card.** Cards are for durable, retrievable knowledge that the learner will need cold and doesn't get enough natural repetition to keep. In rough priority:

- **Quantities** — "roughly how long is a datacenter round trip?" Experts reason from magnitudes; these must be instant.
- **Discriminations** — "when A over B, and where's the dividing line?" The highest-value type, and the most under-used.
- **Failure signatures** — "you see symptom X; what are the two likely causes?" Turns book knowledge into debugging ability.
- **Mechanisms** — "walk the steps of a page fault." Only where the mechanism is genuinely load-bearing.

**What doesn't.** Definitions they'll re-derive from a mental model. History and trivia. Anything they use daily — natural repetition already covers it, and reviewing it wastes the queue. Anything so long the answer is a paragraph; split it or cut it.

Aim for **2–4 cards per mastered concept**. A bloated queue turns Phase 0 into a chore and the whole practice gets abandoned — the constraint is what keeps it alive.

Write cards so the front demands *production*, not recognition. "What is idempotency?" is weak. "You're adding retries to a payment endpoint. What must be true first, and what breaks if it isn't?" is strong.

## The 0–5 grading scale

Grade what actually happened, not what you wish had. Inflated grades push cards out to intervals the learner hasn't earned, they then fail silently in the real world, and the whole system's value quietly evaporates.

| Score | Meaning |
| --- | --- |
| 0 | Blank. No recall at all. |
| 1 | Wrong, but recognized the answer once shown. |
| 2 | Wrong, or needed a hint to reach it. |
| 3 | Correct, with real effort or a long pause. |
| 4 | Correct, slight hesitation. |
| 5 | Instant, complete, confident. |

Below 3 is a lapse: the interval resets and the card comes back tomorrow. A card lapsing twice means the underlying concept isn't `solid` regardless of what `map.md` says — demote the node and re-teach.

## Using the script

`scripts/mastery.py`, stdlib only, no dependencies.

```bash
# Start a topic
python scripts/mastery.py init --topic distributed-systems

# What's due right now, as text (the HTML reviewer is the usual path)
python scripts/mastery.py due --topic distributed-systems --limit 10

# Add a card after a mastery gate passes
python scripts/mastery.py add --topic distributed-systems --concept consistency-models \
  --type discrimination \
  --front "During a partition, what are you choosing between — and what are you not?" \
  --back "Availability vs consistency. Not whether to tolerate partitions."

# Apply a whole review session — paste the string review.html hands back
python scripts/mastery.py grade --topic distributed-systems --batch "a3f2=4 5735=2"

# Or a single card
python scripts/mastery.py grade --topic distributed-systems --id a3f2 --score 4

# Overview: cards, due count, lapse-prone concepts
python scripts/mastery.py status --topic distributed-systems

# All topics with due cards
python scripts/mastery.py topics
```

Scheduling is SM-2: correct answers multiply the interval by an ease factor that drifts with performance; lapses reset to one day. Let the script own the dates.

Note that `review.html` deliberately does **not** write to `cards.jsonl` — it hands back a paste string instead. Keeping the queue on disk as the only writer means the schedule can't fork when the page is opened on a second machine or from a stale tab, and a forked schedule is worse than no schedule because it's still trusted.

## Rendering

```bash
python scripts/render.py dash   --topic <slug> --open   # from map.md
python scripts/render.py review --topic <slug> --open   # from cards.jsonl
python scripts/render.py lesson --topic <slug> --concept <node> \
       --content <fragment.html> --title "..." --lede "..." --open
```

Regenerate `dash` whenever `map.md` states change — it's a view, and a stale view showing a node as `shaky` after it passed is quietly demoralizing. Component markup and authoring rules: `references/pages.md`.
