# Diagnosis

How to find out what someone actually knows, in about ten minutes, without asking them.

## Contents

- [Why self-report fails](#why-self-report-fails)
- [The L0–L5 rubric](#the-l0l5-rubric)
- [The six probe types](#the-six-probe-types)
- [Running the diagnostic](#running-the-diagnostic)
- [Reading the results](#reading-the-results)
- [Calibration](#calibration)
- [Worked example: diagnosing "React hooks"](#worked-example-diagnosing-react-hooks)
- [Re-diagnosing later](#re-diagnosing-later)

## Why self-report fails

"What's your level with X?" produces noise in both directions. Beginners overestimate because they don't know what they don't know — the unknown territory is invisible to them, so the map looks small. Experienced people underestimate because they've seen enough of the field to know how much is left. Neither number tells you anything you can teach from.

More importantly, level is the wrong variable. Two people can both be "intermediate at SQL" where one has clean gaps (never learned window functions) and the other has a confident misconception (thinks an index makes every query faster). The first needs new material. The second needs something demolished first, and if you teach on top of it, everything you build inherits the fault.

So: probe for **specific beliefs**, and derive the level from what you observe.

## The L0–L5 rubric

Assign per concept node, not per topic. Someone can be L4 on HTTP semantics and L1 on TLS.

| Level | Name | Can do | Tell |
| --- | --- | --- | --- |
| L0 | Unaware | Nothing; may not know the term | "Never heard of it" |
| L1 | Recognizer | Follows a tutorial, recognizes the name and rough purpose | Correct vocabulary, no mechanism behind it |
| L2 | Applier | Uses it on the happy path with docs open | Works when the example matches; stuck the moment it doesn't |
| L3 | Practitioner | Uses it unaided, debugs it, knows the common failure modes | Can fix it when it breaks; still treats it as a black box inside |
| L4 | Designer | Knows the tradeoffs, when *not* to use it, can extend it | Volunteers "it depends, because…" with a real because |
| L5 | Authority | Knows the internals, the history, the edge cases; could reimplement it; can teach it | Knows where the abstraction leaks and what the open problems are |

Most "I want to be an expert" requests mean **L4**. Getting there means the design space and the failure modes, not more features. L5 is real but usually needs sustained production exposure that no tutoring loop supplies on its own — be honest about that when the request implies otherwise.

The rubric's practical use: it tells you which probe types to write. You cannot detect L4 with a definition question, and you cannot detect L1 with a design question.

## The six probe types

Ordered by the level they discriminate. Each one has a job; don't write six of the same kind.

**1. Define-in-your-own-words** — *separates L0 from L1.*
"In two sentences, what is a database index and what is it for?"
Cheap, fast. Watch for definitions that are just the name expanded ("it indexes the data") — that's L0 wearing L1's clothes.

**2. Predict** — *separates L1 from L2. The highest-value probe type.*
"What does this print?" / "This query takes 4ms on 1k rows. Roughly what at 10M rows, and why?"
This is the one that matters most, because it tests whether the model in their head actually *runs*. Someone at L1 has a label; someone at L2 has a mechanism that produces predictions. Prediction is also unfakeable in a way definitions aren't.

**3. Discriminate** — *separates L2 from L3/L4.*
"When would you reach for a queue instead of a direct call? Give me a case where the queue is the wrong choice."
The second half is the real probe. Anyone can list benefits. Knowing where something fails is practitioner knowledge, and the inability to name a downside is the clearest L2 signal there is.

**4. Debug** — *separates L2 from L3.*
"Here's code that deadlocks intermittently. Where would you look first, and why there?"
Show them something broken. Debugging demands a causal model; describing doesn't. Note that *where they look first* is more informative than whether they find it.

**5. Design** — *separates L3 from L4.*
"Design rate limiting for an API at 50k req/s across 12 regions. What breaks first?"
Open-ended, under constraint. Listen for whether constraints actually drive their choices or just decorate them.

**6. Frontier** — *detects L5.*
"What's the known weakness of this approach? What would you change if you were designing it today?"
Only worth asking if rounds 1–5 came back strong. Asking it early just produces an awkward "I don't know."

## Running the diagnostic

**Round 1 — one message, 4–6 probes, ascending.** Span the range: start clearly below where you expect them, end clearly above. You need both a floor and a ceiling; probes clustered at one difficulty tell you nothing about the boundary, and the boundary is the whole point.

Frame it so being wrong is cheap:

> Before I plan anything, six quick questions so I don't waste your time teaching what you already know or skipping something you need. Wrong answers and "no idea" are genuinely the useful ones — a fast "no idea" tells me more than a hedged guess. Tag each with **high / med / low** confidence.

That framing matters. Learners who feel tested perform to impress, hedge, and pad, and you get worse data. Learners who understand this is instrumentation answer honestly.

**Round 2 — 2–3 adaptive probes.** After reading round 1, aim at the boundary. If they nailed everything through discrimination and stumbled on design, probe design from a different angle rather than accepting one data point. If they contradicted themselves, probe the contradiction directly.

**Hold all corrections until both rounds are done.** Correcting probe 2 teaches them the answer to probe 5, and you've destroyed the measurement. Acknowledge receipt neutrally ("got it, two more") and move on.

**Then debrief in one pass.** Go through what was right, what was wrong, what was interesting. This debrief is itself high-value learning — they've just generated attempts, so their memory is primed to accept correction (retrieval followed by feedback is one of the strongest effects in the literature). Don't rush it to get to the "real" teaching; this *is* real teaching.

**Keep the total under ~10 minutes of their time.** Diagnosis that feels like an exam kills motivation before the first lesson.

## Reading the results

The pattern matters more than the score.

| Pattern | Reading | What to do |
| --- | --- | --- |
| Clean ceiling — right up to a point, then "no idea" | Healthy gap, good calibration | Start right at the ceiling. Easiest case. |
| Right on hard, wrong on easy | Learned top-down from applied work; foundations were skipped | Backfill the foundation *fast* — they'll pick it up quickly and it'll unlock a lot at once |
| Correct vocabulary, no mechanism | L1 masquerading as L3. Read a lot, built little | Go straight to build-from-scratch. Do not add vocabulary. |
| Confident and wrong | **Misconception. Top priority.** | Don't just state the truth — engineer a contradiction (below) |
| Hedging everything, mostly right | Underconfident; knows more than they show | Say so explicitly. Skip ahead. Confidence is the actual bottleneck here. |
| Scattered — random hits and misses | Patchy exposure, no spine | Rebuild the dependency chain in order; don't chase the individual holes |

### Demolishing a confident misconception

Stating the correct fact doesn't work. A confidently-held wrong model is load-bearing — it explains things for them, so it defends itself, and a contradicting sentence just gets filed as an exception.

What works is making the model fail *in front of them*, from their own prediction:

1. Get them to commit to a prediction their model implies. ("Index on `status`, 3 values, 10M rows — faster or slower?")
2. Run it, or show the real result. Let the gap land.
3. *Now* ask why. The confusion is doing the work; they're motivated and their model is open.
4. Give the correct mechanism and have them re-predict a fresh case with it.

This costs more turns than a correction and is worth every one. Corrections bounce off; contradicted predictions stick.

## Calibration

The confidence tags give you a second axis, and it's often more actionable than correctness:

|  | Correct | Wrong |
| --- | --- | --- |
| **High confidence** | Solid. Skip it. | 🔴 **Misconception — highest priority** |
| **Low confidence** | Knows it, doesn't trust it — needs reps, not teaching | Clean gap — normal teaching |

The red cell is where the real damage lives. Everything built on top of a confident wrong belief inherits the fault, and the learner has no way to detect it themselves — that's precisely what confidence means here.

The bottom-left cell is a nice free win: tell them directly that they got it right and should trust themselves. Underconfidence makes people re-study things they already know, which is a pure waste of their hours.

Note calibration tendencies in `profile.md`. Someone chronically overconfident needs harder mastery gates and more unaided production; someone chronically underconfident needs to be pushed forward faster than they'll ask to go.

## Worked example: diagnosing "React hooks"

Round 1, sent as one message:

1. *(define)* "What problem do hooks solve that class components didn't?"
2. *(predict)* "`useEffect` with `[]` vs no dependency array vs `[count]` — when does each fire?"
3. *(predict)* "This component re-renders in an infinite loop. `useEffect(() => setItems([...items, x]), [items])`. Why?"
4. *(discriminate)* "`useMemo` vs `useCallback` — when is each actually worth it, and when is adding one a net loss?"
5. *(debug)* "A stale value shows up inside a `setInterval` callback set up in `useEffect`. What's happening?"
6. *(design)* "You need state shared across 30 components with frequent updates. Context, a store, or something else — what drives the call?"

Reading it:
- Strong on 1–2, dies at 3 → L2. Knows the API, no mental model of the render cycle. Teach the cycle, then re-run 3.
- Fluent through 4 but 5 gets a shrug → L3 with a closure gap. Very common and very fixable — one targeted build.
- Confidently claims `useMemo` "makes components faster" on 4 → 🔴 misconception. Have them predict, then measure a memo'd vs non-memo'd render in a profiler. The number does the teaching.
- Handles 6 with real tradeoff reasoning → L4. Move to genuinely hard ground: concurrent rendering, `useSyncExternalStore`, or the reconciler internals.

## Re-diagnosing later

Re-diagnose when the map stops predicting: a node keeps failing its gate, they breeze through three nodes in a row, or they return after a long break. A short 3-probe check on the frontier is enough — don't re-run the full battery, it's tedious and you already have most of the picture.

Spaced-repetition grades are also continuous diagnosis. A card repeatedly graded ≤2 means the underlying node isn't `mastered` no matter what `map.md` says. Trust the grades over the label and demote the node.
