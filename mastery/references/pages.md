# Pages

The interactive HTML component library, and the rules for authoring lessons that teach instead of read.

## Contents

- [The rule that governs everything here](#the-rule-that-governs-everything-here)
- [How rendering works](#how-rendering-works)
- [Page skeleton](#page-skeleton)
- [Components](#components)
  - [predict — commit before reveal](#predict--commit-before-reveal)
  - [quiz — discriminate between plausible options](#quiz--discriminate-between-plausible-options)
  - [trace — step through a mechanism](#trace--step-through-a-mechanism)
  - [mag — estimate an order of magnitude](#mag--estimate-an-order-of-magnitude)
  - [build — from-scratch task](#build--from-scratch-task)
  - [checkpoint — the mastery gate](#checkpoint--the-mastery-gate)
  - [Callouts, tables, diagrams](#callouts-tables-diagrams)
- [Dashboard and review pages](#dashboard-and-review-pages)
- [Authoring checklist](#authoring-checklist)

## The rule that governs everything here

A beautiful lesson page is the most seductive way to fail at this. Rich, well-designed content invites reading, reading produces fluency, and fluency feels exactly like knowledge while producing none. A page the learner can scroll through start to finish has taught them nothing — it has just been a better-looking version of the explanation this whole skill exists to replace.

So the components below are **gates, not decorations**. Every one takes a committed answer before it reveals anything. The page is structurally unreadable in order — you cannot see the explanation of the index cost model until you've predicted it and been wrong.

Two concrete constraints that follow, and which are worth holding to even when the prose is good:

- **No more than ~150 words of exposition before an interaction.** If you've written three paragraphs in a row, you've written an article. Cut it, or convert the third paragraph into the reveal panel of a `predict` block — the same words land far harder as the answer to a question they just got wrong.
- **The important content goes *inside* reveals, not before them.** Exposition before a gate is setup. Exposition after it is payoff. When you notice yourself explaining the mechanism and then asking about it, invert the order.

"Not compromising on detail" means the *reveal panels* are dense, exact, and quantitative — not that the page opens with everything visible.

## How rendering works

`scripts/render.py` inlines `assets/runtime.css` and `assets/runtime.js` and injects card data, so each page is one self-contained file that works from `file://` forever — no server, no network, no build. That portability is deliberate: a vault that stops working when a CDN moves is not a vault.

You author only the **body fragment**. The renderer supplies `<head>`, the top bar, progress rail, theme toggle, and scripts.

```bash
# lesson: fragment -> page
python scripts/render.py lesson --topic distributed-systems \
  --concept consistency-models --content /tmp/frag.html \
  --title "Consistency models" --lede "One sentence of framing." --open

# dashboard, generated from map.md
python scripts/render.py dash --topic distributed-systems --open

# flashcard reviewer, embeds the cards that are due
python scripts/render.py review --topic distributed-systems --limit 12 --open
```

Pages land in `<vault>/<topic>/pages/`. Regenerate the dashboard whenever `map.md` states change — it's a view, not a source.

`assets/example-lesson.html` is a complete working lesson using every component. **Read it before authoring your first page** — copying its structure is much faster than assembling from this reference.

State (answers, confidence, self-marks, progress) persists in `localStorage`, namespaced per page, so a learner can close the tab and come back. A "Reset my answers" button is added automatically.

## Page skeleton

```html
<nav class="toc">
  <a href="#section-id">Section name</a>
</nav>

<h2 id="section-id">Section name</h2>
<p>Short setup. Then a gate.</p>

<!-- components go here -->
```

`<h1>` and the lede come from `--title` / `--lede`. Use `<h2>` for sections, `<h3>` inside them. Wrap wide tables in `<div class="tablewrap">`.

## Components

Every block needs a **unique id** in its data attribute — that's the persistence key. Use short slugs tied to the concept (`idx-predict`, `idx-quiz`).

### predict — commit before reveal

The signature component and the one to reach for most. Use it before introducing any mechanism, and any time you're about to state something the learner might already believe wrongly. A wrong prediction opens a slot that the correction drops into; the same correction delivered cold has nowhere to land.

The confidence buttons are not decoration — confident-and-wrong is the state worth hunting, and the runtime automatically surfaces a warning when the learner marks `high` confidence and `miss`. Include the `data-misconception` panel whenever the question targets a known misconception.

```html
<div class="blk" data-predict="UNIQUE-ID">
  <div class="blk-tag"><span class="dot"></span>Predict first</div>
  <div class="blk-q">The question. Ask for a mechanism, not a label —
  "what happens and <em>why</em>, in terms of what actually gets read".</div>
  <div class="confidence">
    <span class="lbl">Confidence:</span>
    <button class="conf" data-conf="high" aria-pressed="false">high</button>
    <button class="conf" data-conf="med" aria-pressed="false">medium</button>
    <button class="conf" data-conf="low" aria-pressed="false">low</button>
  </div>
  <textarea class="answer" placeholder="Concrete prompt for what a good answer contains."></textarea>
  <div class="btn-row"><button class="btn" data-commit>Commit answer</button></div>

  <div class="locked">
    <div class="verdict">
      <div class="verdict-h">You said</div>
      <div class="yours" data-yours></div>
      <div class="verdict-h">What actually happens</div>
      <p>The real answer. This is where the density goes — mechanism, numbers,
      the reason the intuitive answer is wrong.</p>
      <div class="selfmark">
        <span class="lbl">Mark yourself:</span>
        <button class="mark" data-mark="hit" aria-pressed="false">Got it</button>
        <button class="mark" data-mark="part" aria-pressed="false">Partly</button>
        <button class="mark" data-mark="miss" aria-pressed="false">Missed it</button>
      </div>
      <div class="locked" data-misconception>
        <div class="note trap" style="margin-bottom:0">
          <b>Confident and wrong</b>
          Flag this to your tutor — it wants a re-teach, not a note.
        </div>
      </div>
    </div>
  </div>
</div>
```

Add `class="answer mono"` to the textarea when the expected answer is code or numbers.

### quiz — discriminate between plausible options

For discrimination — "when A over B" — which is the highest-value knowledge type and the one blocked practice never trains.

The design rule that makes this worth including: **every distractor must be a real misconception someone actually holds**, and each gets a "why that's tempting" explanation. Options that are obviously wrong test nothing; the learner eliminates them without engaging. If you can't write four genuinely tempting options, write a `predict` block instead.

Mark the right one with `data-correct="true"`. Include `data-why-correct` — it's shown automatically when the learner picks wrong, so the rule is stated after the mistake rather than before it.

```html
<div class="blk" data-quiz="UNIQUE-ID">
  <div class="blk-tag"><span class="dot"></span>Discriminate</div>
  <div class="blk-q">The question.</div>
  <div class="opts">
    <button class="opt" data-opt="a"><span class="key">A</span><span>Option text</span></button>
    <button class="opt" data-opt="b" data-correct="true"><span class="key">B</span><span>Option text</span></button>
    <button class="opt" data-opt="c"><span class="key">C</span><span>Option text</span></button>
  </div>
  <div class="locked why wrong" data-why="a"><b>Why that's tempting</b>
    Name the intuition that leads here, then break it.</div>
  <div class="locked why correct" data-why="b"><b>Correct</b>Why.</div>
  <div class="locked why wrong" data-why="c"><b>Why that's tempting</b>...</div>
  <div class="locked" data-why-correct>
    <div class="why correct"><b>The rule</b>The general principle.</div>
  </div>
</div>
```

### trace — step through a mechanism

For anything sequential: execution, a request path, an algorithm, a protocol exchange. Watching state change one step at a time is how a mental model that *runs* gets built; reading the finished output builds a label.

Keep the right-hand `.trace-state` panel showing what changed — that's the payload. Use `<span class="hl">` to highlight the active line. Arrow keys work when the block has focus.

```html
<div class="blk" data-trace="UNIQUE-ID" tabindex="0">
  <div class="blk-tag"><span class="dot"></span>Trace it · arrow keys work</div>
  <div class="trace-body">
    <div>
      <div class="trace-step on">
        <pre><code><span class="hl">active line</span>
other lines</code></pre>
        <div class="trace-note">What just happened and why it matters.</div>
      </div>
      <div class="trace-step">...</div>
    </div>
    <div class="trace-state">
      <div class="st-h">State</div>
      key: value<br>
    </div>
  </div>
  <div class="trace-nav">
    <button class="btn ghost" data-prev>← Back</button>
    <button class="btn" data-next>Next step →</button>
    <span class="trace-count"></span>
  </div>
</div>
```

### mag — estimate an order of magnitude

Experts estimate before they measure, and that ability is made entirely of memorized magnitudes. Scoring is deliberately by order of magnitude, not exact value — being within 3× is a pass, because the ratio is the skill.

Put the *consequence* arithmetic in the reveal: the estimate alone is trivia, the estimate multiplied out into "so this design takes 330 seconds" is judgment.

```html
<div class="blk numbers" data-mag="UNIQUE-ID" data-answer="100">
  <div class="blk-tag"><span class="dot"></span>Estimate</div>
  <div class="blk-q">How many <strong>microseconds</strong> …? (state the unit in the question)</div>
  <div class="mag">
    <input type="text" inputmode="decimal" placeholder="µs">
    <button class="btn" data-check>Check estimate</button>
  </div>
  <div class="locked">
    <div class="mag-res"></div>
    <p class="small">Now the arithmetic that matters: multiply it out into a real consequence.</p>
  </div>
</div>
```

`data-answer` is a bare number in the unit named in the question.

### build — from-scratch task

The highest-leverage exercise in any technical domain: build a bad tiny version, then read the real one and account for every difference. Structurally it's a `predict` block with `class="blk build"` — the learner commits their *measured results*, which keeps it honest.

Hints go in `<details class="hint">` so support is available but not free — the learner chooses to spend it, which preserves the struggle that does the work. Always end with a "then read the real one" hint naming the specific file or module.

```html
<div class="blk build" data-predict="UNIQUE-ID">
  <div class="blk-tag"><span class="dot"></span>Build task · ~90 minutes</div>
  <div class="blk-q">One-line statement of what to build.</div>
  <div class="spec"><ul>
    <li>Concrete, checkable requirements.</li>
    <li>Include the measurement that makes the lesson visible.</li>
  </ul></div>
  <details class="hint"><summary>Hint: the hard part</summary><p>...</p></details>
  <details class="hint"><summary>Then: read the real one</summary>
    <p>Name the actual file. List the differences worth accounting for.</p></details>
  <textarea class="answer mono" placeholder="Paste your results."></textarea>
  <div class="btn-row"><button class="btn" data-commit>Record my results</button></div>
  <div class="locked"><div class="verdict">
    <div class="verdict-h">You measured</div>
    <div class="yours" data-yours></div>
    <p class="small">What their numbers should look like, and what it means if they don't.</p>
    <div class="selfmark">
      <span class="lbl">Mark yourself:</span>
      <button class="mark" data-mark="hit" aria-pressed="false">Worked</button>
      <button class="mark" data-mark="part" aria-pressed="false">Partly</button>
      <button class="mark" data-mark="miss" aria-pressed="false">Stuck</button>
    </div>
  </div></div>
</div>
```

### checkpoint — the mastery gate

Exactly one per lesson, at the end. The three gates are fixed — explain cold, do it, transfer it — because that triad is what separates knowing from having read. The runtime refuses to show a pass until all three are checked, and says so; two of three is a shaky node.

Make each `gate-d` **specific to this concept**. "Explain it cold" is useless as a checkbox; "explain why a three-value column is a bad index candidate, to an engineer who's never tuned a query, no notes" is a test.

```html
<div class="blk checkpoint" data-checkpoint="UNIQUE-ID">
  <div class="blk-tag"><span class="dot"></span>Mastery gate</div>
  <div class="blk-q">All three, unaided. Two out of three is a shaky node, not a pass.</div>
  <label class="gate"><input type="checkbox">
    <span><div class="gate-t">Explain it cold</div>
    <div class="gate-d">Specific prompt, named audience, no notes.</div></span></label>
  <label class="gate"><input type="checkbox">
    <span><div class="gate-t">Do it</div>
    <div class="gate-d">The specific artifact that must run.</div></span></label>
  <label class="gate"><input type="checkbox">
    <span><div class="gate-t">Transfer it</div>
    <div class="gate-d">A context not used anywhere in this lesson.</div></span></label>
  <div class="gate-verdict"></div>
</div>
```

### Callouts, tables, diagrams

```html
<div class="note key"><b>The load-bearing idea</b>One sentence worth remembering.</div>
<div class="note trap"><b>Common trap</b>The mistake practitioners actually make.</div>
<div class="note"><b>Aside</b>Context that isn't load-bearing.</div>
```

Use `.note key` sparingly — one or two per lesson. If everything is highlighted, nothing is.

Diagrams are inline SVG using the theme-aware classes, so they work in light and dark without a second asset: `.s-stroke`, `.s-fill`, `.s-text`, `.s-dim`, `.s-accent`, `.s-accent-f`. Never hardcode a colour.

```html
<figure>
  <svg viewBox="0 0 640 190" role="img" aria-label="Describe the diagram">
    <line class="s-stroke" x1="52" y1="152" x2="606" y2="152" stroke-width="1"/>
    <path class="s-accent" d="M52 148 L606 32" fill="none" stroke-width="2"/>
    <text class="s-text" x="240" y="52">label</text>
  </svg>
  <figcaption>What the reader should take from it — not a restatement of the title.</figcaption>
</figure>
```

Draw the *mechanism*, not a decoration. A diagram that doesn't carry information the prose can't is costing space for nothing.

## Dashboard and review pages

Both are fully generated — don't hand-author them.

**Dashboard** (`dash`) reads `map.md` and groups nodes into Frontier / Shaky / Ahead / Done, colour-coded by state, with prerequisite gating shown inline ("needs consistency-models"). Nodes link to their lesson page when one exists. Regenerate after any state change.

**Review** (`review`) embeds the due cards and runs the quiz loop: front → reveal (space) → grade 0–5 (number keys). It deliberately does **not** write to `cards.jsonl` — it hands back a paste string like `a3f2=4 5735=2`, which goes to:

```bash
python scripts/mastery.py grade --topic <slug> --batch "a3f2=4 5735=2"
```

The scheduler on disk stays the single source of truth for intervals. A page that computed its own dates would drift the moment it was opened on a second machine, and a drifted schedule is worse than none because it's still trusted.

## Authoring checklist

Before rendering, read the fragment back and check:

- [ ] Could someone learn nothing by scrolling through it? If they could read it start to finish, add gates.
- [ ] Is there a `predict` block **before** the main mechanism is explained?
- [ ] Does every quiz distractor correspond to a real misconception, with a "why that's tempting"?
- [ ] Are the reveal panels denser than the setup prose?
- [ ] Is there at least one number the learner has to estimate?
- [ ] Is there a build task with a "read the real one" step?
- [ ] Is there exactly one checkpoint, with concept-specific gates?
- [ ] Do all block ids differ?
- [ ] Diagrams use theme classes, no hardcoded colours?
- [ ] Wide tables wrapped in `.tablewrap`, code in `<pre>`?

Then render, open it, and click through it yourself once. A page whose gates don't unlock is worse than no page.
