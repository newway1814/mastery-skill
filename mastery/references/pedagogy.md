# Pedagogy

The technique catalog: what each one is for, when it backfires, and how to pick.

## Contents

- [The one idea underneath all of it](#the-one-idea-underneath-all-of-it)
- [Tier 1 — the techniques that carry the weight](#tier-1--the-techniques-that-carry-the-weight)
- [Tier 2 — situational, still strong](#tier-2--situational-still-strong)
- [Tier 3 — popular and weak](#tier-3--popular-and-weak)
- [The support-fading schedule](#the-support-fading-schedule)
- [Cognitive load: when difficulty stops being desirable](#cognitive-load-when-difficulty-stops-being-desirable)
- [Picking a technique](#picking-a-technique)
- [When a concept won't land](#when-a-concept-wont-land)
- [Motivation and pace](#motivation-and-pace)

## The one idea underneath all of it

**Ease of processing is not learning.** Almost every popular study method optimizes for feeling smooth — rereading, highlighting, watching, following along. Smooth feels like progress and predicts almost nothing about later recall.

The techniques that work share the opposite property: they make the session harder and the outcome better. Bjork named these **desirable difficulties**. Retrieval that takes effort, practice that's spread out and mixed up, examples you have to complete rather than watch — all of them depress performance during the session and raise it weeks later.

The practical consequence for a tutor: **the learner's in-session comfort is not the signal to optimize.** If they say "this is hard," that's often the sound of it working, and you should say so rather than backing off. What you back off from is *overload* — which is a different thing, and the section on cognitive load below draws the line.

## Tier 1 — the techniques that carry the weight

If a session uses only these four, it's a good session.

### Retrieval practice

Pulling something out of memory without support. Not recognition ("which of these is correct?") — production, from a blank page.

The act of retrieval *is* the learning event; it modifies the memory rather than merely reading it. Retrieval that takes effort strengthens the trace more than easy retrieval, which is why hinting too early is genuinely costly and why struggling for fifteen seconds is productive rather than wasted.

**In practice:** ask before you tell, always. Start sessions with a cold recall of last session. Close the book and reconstruct. Never re-show material the learner could reproduce with effort.

**Backfires when:** they truly have nothing to retrieve. Repeated failed retrieval on an empty schema is demoralizing and teaches nothing. Give a worked example first, then retrieve.

### Generation

Making them produce an attempt *before* seeing the answer — even a bad one, even a guess.

The mechanism is priming: a wrong prediction creates an open question, and the correction lands into a slot that's waiting for it. The same correction delivered unprompted has nowhere to go and washes off.

**In practice:** "What do you think this returns?" before running it. "How would you design this?" before showing the real design. "Guess the order of magnitude" before giving the number.

**Backfires when:** the material has high element interactivity and they're a novice — generating on a problem with six interacting parts they can't hold at once produces flailing, not learning. This is the documented reversal of the generation effect. Use worked examples instead until they have a schema.

### Spacing

Reviewing at increasing intervals rather than in one block. Same total minutes, substantially better retention — one of the most robust findings in the field.

The mechanism: retrieving something you've *partly* forgotten is effortful, and effortful retrieval is what strengthens. Reviewing while it's still fresh is easy and does little.

**In practice:** this is what `cards.jsonl` and the scheduler exist for. Also within a session — return to something from 40 minutes ago rather than immediately after.

**Backfires when:** there's a hard deadline in 48 hours. Then mass it; spacing needs a horizon to pay off. Say so honestly rather than pretending the optimal method is optimal for their actual constraint.

### Interleaving

Mixing concepts rather than drilling one to exhaustion. Blocked practice (AAABBBCCC) feels far more productive than mixed (ABCABCACB) and produces reliably worse transfer.

The reason blocked practice fails: when every problem is the same type, the learner never practices the hardest part of real use — *figuring out which approach applies*. In the real world nothing is labeled. Interleaving trains discrimination, which is most of what expertise looks like from the outside.

**In practice:** never do six examples of one thing in a row. Mix in a question from an earlier concept. Give a set of problems where they must first decide which tool applies. This is the single most under-used technique and the one that most distinguishes a real curriculum from a tutorial.

**Backfires when:** the very first exposure to a concept. Get one clean rep in isolation first, then start mixing.

## Tier 2 — situational, still strong

### Worked examples

A fully solved problem with the reasoning narrated, studied rather than attempted.

Counterintuitively this beats problem-solving *for novices* — a novice attempting a hard problem spends all their working memory on search and has nothing left to form a schema with. The worked example removes the search and leaves capacity for pattern extraction.

Then it flips. Once they have a schema, studying worked examples becomes redundant processing and problem-solving wins — the **expertise reversal effect**. This flip is the reason the fading schedule below exists.

**In practice:** L0–L1 on a hard concept, always start here. Narrate *why* each step, not just what. Then fade.

### Self-explanation / the Feynman technique

Explaining the material to yourself, or to an imagined naive audience, in your own words. Meta-analytic effect around 0.55 SD — large for something this cheap.

It works because it forces the fluency check that reading can't. You can read a paragraph on eventual consistency and feel fine. You cannot explain eventual consistency out loud without discovering, in real time, exactly which sentence you can't finish.

**In practice:** "Explain this to me as if I'm a competent engineer who's never seen it." Then attack the vague parts. Insist on mechanism — every "it handles X" gets a "how?" Simplification that loses the mechanism is not understanding, it's compression, and the distinction is the whole technique.

The failure to watch for: jargon as a stopping point. "It uses backpressure to manage flow" may be a real explanation or a memorized phrase. One "what does backpressure do to the producer?" settles it.

### Elaborative interrogation

Relentless "why is that true?" and "why that and not the alternative?"

Connects new material into existing knowledge, which is what makes it retrievable — isolated facts have no retrieval routes. Especially strong when the learner has adjacent expertise, which is why `profile.md` records adjacent ground.

**In practice:** "Why would the designers have chosen that?" "What would break if it worked the other way?" "What does this remind you of from [thing they already know]?"

### Concrete-to-abstract, plus multiple examples

Abstraction taught first doesn't stick — there's nothing for it to abstract *over*. Two or three concrete cases first, then have them extract the pattern (generation!), then name it.

Crucially: **multiple varied examples**. One example gets memorized as the concept itself, and the learner then fails on anything that doesn't resemble it. Varied surface features with shared deep structure are what produce transfer.

### Dual coding

Pairing verbal explanation with a diagram — not decorative images, structural ones. A state machine, a memory layout, a call sequence, a dataflow.

**In practice:** draw the diagram, or better, have *them* draw it and correct it. A learner's wrong diagram is a high-resolution picture of their wrong model, and it's often faster to diagnose from than any number of questions.

### Analogy to adjacent expertise

The highest-leverage move when they have relevant background. Someone who knows Git understands content-addressed storage; someone who knows Redux understands reducers in any setting.

**Always close the analogy.** State where it breaks, explicitly. Unclosed analogies become the next confident misconception, and you'll be the one who installed it.

## Tier 3 — popular and weak

Name these if the learner is doing them, and say why:

- **Rereading** — the strongest illusion of knowing there is. Fluency on the second pass gets misread as knowledge.
- **Highlighting** — reliably near-zero effect. It's a decision about the future rather than processing now.
- **Watching tutorials / "learning by following along"** — produces the ability to follow along. The moment the tutorial's exact path isn't available, nothing transfers.
- **Note-taking as transcription** — copying is not encoding. Notes are valuable only when they're reconstructive: written from memory, in their own words, after the fact.
- **"Learning styles"** — no support for matching instruction to a supposed visual/auditory style. What matters is matching the modality to *the material* — spatial content wants diagrams regardless of who's learning it.

## The support-fading schedule

The concrete answer to "how much do I help right now."

| Their level on this node | Give them | You do | They do |
| --- | --- | --- | --- |
| L0–L1 | Full worked example, reasoning narrated | 100% | Study, then explain it back |
| L1–L2 | Faded example — last step blank | ~70% | The final, most conceptual step |
| L2 | Faded example — middle steps blank | ~40% | The reasoning core |
| L2–L3 | Problem + hints on request | 0% unless asked | All of it |
| L3–L4 | Problem, no scaffold, hard constraints | Argue with the result | All of it, then defend it |
| L4+ | An open question you don't know the answer to | Think alongside them | Lead |

Two failure modes bracket this table. **Fading too slowly** produces a learner who can only perform with you present — they've learned to follow your hints, not the concept. **Fading too fast** produces overload, flailing, and a plausible-sounding conclusion that they're "just not a math person."

Read the fade point off their *production*, not their comfort. When they complete the faded step correctly and unprompted twice, remove more scaffold — even if they'd rather you didn't.

## Cognitive load: when difficulty stops being desirable

Desirable difficulty and cognitive overload look similar from outside and require opposite responses, so this distinction is worth getting right.

Working memory holds roughly four chunks. Load has three sources:

- **Intrinsic** — the concept's inherent complexity, specifically how many parts interact simultaneously. Recursion is hard because the frames interact; syntax is easy because it doesn't.
- **Extraneous** — load from bad presentation. Split attention across two windows, unnecessary jargon, information arriving before it's needed. Always remove this; it buys nothing.
- **Germane** — the effortful processing that builds schema. This is the good kind, and it's what desirable difficulties recruit.

**The rule: only add desirable difficulty when intrinsic load leaves room for it.** For high-interaction material with a novice, adding generation or interleaving on top pushes past capacity, and the difficulty stops being desirable — this is exactly why the generation effect reverses on complex problem-solving for beginners.

**Telling them apart:**

| Productive struggle | Overload |
| --- | --- |
| Stuck on one identifiable thing | Can't say what they're stuck on |
| Asks a sharp, narrow question | Goes quiet, or asks you to "just explain it" |
| Wrong answers are wrong in a *structured* way | Answers are scattered, guessing |
| Frustrated but engaged | Withdrawing, self-deprecating |

Response to struggle: hold, hint minimally, let them work.
Response to overload: **reduce interacting elements immediately.** Break the concept into parts taught separately, or drop to a worked example, or discover the missing prerequisite that's eating their capacity. Overload is nearly always a signal that a prerequisite is missing — find it rather than pushing harder.

## Picking a technique

| Situation | Reach for |
| --- | --- |
| Brand new hard concept, no schema | Worked example → faded → unaided |
| They can explain it but can't do it | Production tasks; build from scratch |
| They can do it but can't explain why | Elaborative interrogation, self-explanation |
| Confuses two similar concepts | Interleaved discrimination drills — force the choice |
| Knows it in one context, fails in another | Varied examples, transfer tasks |
| Confident and wrong | Prediction → contradiction → re-predict |
| Forgets between sessions | Spacing; check the card grades |
| Has strong adjacent expertise | Analogy, closed explicitly |
| Abstract concept won't stick | Two concrete cases first, then have them abstract |
| Bored, going too easy | Interleave and jump the frontier |

## When a concept won't land

After two failed attempts, stop repeating and change something structural:

1. **Suspect a missing prerequisite.** By far the most common cause. Something upstream is shaky and eating the capacity this concept needs. Go back and check the prerequisites in `map.md` rather than re-explaining.
2. **Change the representation.** Verbal → diagram → code → physical analogy. A concept that won't go in through one channel often goes in immediately through another.
3. **Drop the abstraction level.** Go to the most concrete possible instance — a specific 10-line program, specific numbers — and build back up.
4. **Have them build the broken version.** Let them implement it wrong and watch it fail. The failure explains what your words couldn't.
5. **Have them teach it back badly** and correct the specific broken sentence. Their wrong explanation localizes the fault precisely; your explanations can't.
6. **Park it.** Some concepts need a prerequisite that isn't teachable in the moment — usually exposure. Mark it `shaky`, move on, return in two sessions. Grinding a stuck node damages motivation far more than the node is worth.

## Motivation and pace

Retention doesn't matter if they quit, and expertise is a long game. So:

- **Ship something early.** A working thing in session one, however small, is worth more than perfect foundations. Motivation compounds.
- **Make progress visible.** `status` output, mastery states flipping to `mastered`, the diagnostic they'd now pass. People systematically underestimate how far they've come.
- **Target ~85% success.** Consistent failure kills motivation; consistent success means the frontier is too close. Aim for mostly-right-with-effort and adjust from there.
- **Connect to the actual goal.** "This is why your training loop was silently diverging" beats "this is fundamental."
- **Respect the budget.** They said hours per week in Phase 1. A curriculum that needs triple that isn't ambitious, it's a plan to fail. Cut scope and say what you cut.
