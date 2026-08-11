#!/usr/bin/env python3
"""Render the mastery vault into self-contained interactive HTML pages.

Stdlib only. CSS and JS are inlined and card data is embedded, so every page
works from file:// with no server, no network, and no build step -- which is
what makes the vault portable and still functional in five years.

    render.py lesson --topic <slug> --concept <slug> --content frag.html
                     [--title T] [--lede L] [--open]
    render.py dash   --topic <slug> [--open]
    render.py review --topic <slug> [--limit N] [--open]

`lesson` takes an HTML *fragment* -- the body content only, authored against
the component library in references/pages.md. Everything else is generated.
"""

from __future__ import annotations

import argparse
import html
import json
import re
import sys
import webbrowser
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mastery import load_cards, parse_due, today, topic_dir, slugify  # noqa: E402

for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):  # pragma: no cover
        pass

ASSETS = Path(__file__).resolve().parent.parent / "assets"
STATES = ("unknown", "shaky", "solid", "mastered")


def asset(name: str) -> str:
    path = ASSETS / name
    if not path.is_file():
        sys.exit(f"missing asset: {path}")
    return path.read_text(encoding="utf-8")


def pages_dir(topic: str) -> Path:
    directory = topic_dir(topic) / "pages"
    directory.mkdir(parents=True, exist_ok=True)
    return directory


def shell(*, title: str, page_id: str, crumb: str, body: str,
          cards: list | None = None, progress: bool = True) -> str:
    """Wrap a body fragment in the full self-contained document."""
    data = ""
    if cards is not None:
        data = "\nwindow.MASTERY_CARDS = " + json.dumps(cards, ensure_ascii=False) + ";"

    rail = (
        '<div class="progress-rail"><div class="progress-fill"></div></div>'
        '<span class="progress-label">0 / 0</span>'
    ) if progress else ""

    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<style>
{asset('runtime.css')}
</style>
</head>
<body>
<div class="topbar"><div class="topbar-in">
  <span class="crumb">{crumb}</span>
  <span class="topbar-spacer"></span>
  {rail}
  <button class="iconbtn" data-theme-toggle title="Toggle theme">◐</button>
</div></div>
<div class="wrap">
{body}
</div>
<div class="done-toast"></div>
<script>
window.MASTERY_PAGE = {json.dumps(page_id)};{data}
{asset('runtime.js')}
</script>
</body>
</html>
"""


# --------------------------------------------------------------------------
# map.md parsing
# --------------------------------------------------------------------------


def parse_map(topic: str) -> tuple[list[dict], list[str]]:
    """Read map.md into node dicts. Tolerant: unparseable nodes still render."""
    path = topic_dir(topic) / "map.md"
    if not path.is_file():
        return [], []

    text = path.read_text(encoding="utf-8")
    frontier = []
    match = re.search(r"^Frontier:\s*(.+)$", text, re.MULTILINE)
    if match:
        frontier = [f.strip() for f in match.group(1).split(",") if f.strip()]

    nodes = []
    pattern = re.compile(r"^###\s+(\S+)\s*(?:\[(\w+)\])?\s*$", re.MULTILINE)
    marks = list(pattern.finditer(text))
    for idx, mark in enumerate(marks):
        end = marks[idx + 1].start() if idx + 1 < len(marks) else len(text)
        block = text[mark.end():end]

        def field(name: str) -> str:
            found = re.search(rf"^{name}:\s*(.+?)(?=\n[A-Z][a-z]+:|\n###|\n##|\Z)",
                              block, re.MULTILINE | re.DOTALL)
            return " ".join(found.group(1).split()) if found else ""

        state = (mark.group(2) or "unknown").lower()
        nodes.append({
            "name": mark.group(1),
            "state": state if state in STATES else "unknown",
            "prereqs": [p.strip() for p in field("Prereqs").split(",")
                        if p.strip() and p.strip() != "—"],
            "unlocks": field("Unlocks"),
            "test": field("Test"),
        })
    return nodes, frontier


# --------------------------------------------------------------------------
# commands
# --------------------------------------------------------------------------


def cmd_lesson(args) -> int:
    content = Path(args.content)
    if not content.is_file():
        sys.exit(f"no content fragment at {content}")

    slug = slugify(args.concept)
    title = args.title or args.concept.replace("-", " ").title()
    topic_title = args.topic.replace("-", " ").title()
    lede = f'<p class="lede">{html.escape(args.lede)}</p>' if args.lede else ""

    body = (
        f'<h1>{html.escape(title)}</h1>\n{lede}\n'
        f'{content.read_text(encoding="utf-8")}\n'
        '<div class="btn-row" style="margin-top:60px">'
        '<button class="btn ghost" data-reset>Reset my answers</button>'
        '</div>'
    )
    crumb = f'<a href="index.html">{html.escape(topic_title)}</a> &nbsp;/&nbsp; <b>{html.escape(title)}</b>'

    out = pages_dir(args.topic) / f"{slug}.html"
    out.write_text(shell(title=f"{title} — {topic_title}", page_id=f"{slugify(args.topic)}/{slug}",
                         crumb=crumb, body=body), encoding="utf-8")
    print(f"wrote {out}")
    if args.open:
        webbrowser.open(out.resolve().as_uri())
    return 0


def cmd_dash(args) -> int:
    nodes, frontier = parse_map(args.topic)
    cards = load_cards(args.topic)
    directory = pages_dir(args.topic)
    now = today()
    due = [c for c in cards if parse_due(c) <= now]
    topic_title = args.topic.replace("-", " ").title()

    counts = {s: sum(1 for n in nodes if n["state"] == s) for s in STATES}
    total = len(nodes) or 1
    pct = round((counts["mastered"] + counts["solid"]) / total * 100)

    parts = [f"<h1>{html.escape(topic_title)}</h1>"]
    parts.append(
        '<p class="lede">Your map. Nodes are gated on unaided production, not on '
        'having read them — a node only moves past <em>shaky</em> when you can '
        'explain it cold, do it, and transfer it.</p>'
    )

    parts.append('<div class="stats">')
    parts.append(f'<div class="stat"><div class="n">{pct}%</div><div class="k">solid or better</div></div>')
    for state in STATES:
        parts.append(f'<div class="stat"><div class="n">{counts[state]}</div><div class="k">{state}</div></div>')
    hot = " hot" if due else ""
    parts.append(f'<div class="stat{hot}"><div class="n">{len(due)}</div><div class="k">cards due</div></div>')
    parts.append("</div>")

    if due:
        parts.append(
            '<div class="btn-row" style="margin:-22px 0 40px">'
            f'<a class="btn" href="review.html">Review {len(due)} due</a>'
            '<span class="small muted">Clear these before new material.</span></div>'
        )

    done = {n["name"] for n in nodes if n["state"] in ("solid", "mastered")}

    def section(heading: str, group: list[dict], note: str = "") -> None:
        if not group:
            return
        parts.append(f"<h2>{html.escape(heading)}</h2>")
        if note:
            parts.append(f'<p class="small muted" style="margin-top:-8px">{note}</p>')
        parts.append('<div class="nodes">')
        for node in group:
            page = directory / f"{slugify(node['name'])}.html"
            blocked = [p for p in node["prereqs"] if p not in done]
            unlocks = f'<div class="un">{html.escape(node["unlocks"])}</div>' if node["unlocks"] else ""
            pill = ""
            if blocked:
                pill = f'<span class="locked-pill">needs {html.escape(", ".join(blocked))}</span>'
            inner = (
                f'<div class="grow"><div class="nm">{html.escape(node["name"])}</div>{unlocks}</div>'
                f'{pill}<span class="badge {node["state"]}">{node["state"]}</span>'
            )
            if page.is_file():
                parts.append(f'<a class="node {node["state"]}" href="{page.name}">{inner}</a>')
            else:
                parts.append(f'<div class="node {node["state"]}">{inner}</div>')
        parts.append("</div>")

    section("Frontier", [n for n in nodes if n["name"] in frontier],
            "Where the next few sessions go. Reachable with help, not without it.")
    section("Shaky", [n for n in nodes if n["state"] == "shaky" and n["name"] not in frontier],
            "Gate attempted and failed. These get re-taught, not re-read.")
    section("Ahead", [n for n in nodes
                      if n["state"] == "unknown" and n["name"] not in frontier])
    section("Done", [n for n in nodes if n["state"] in ("solid", "mastered")
                     and n["name"] not in frontier])

    if not nodes:
        parts.append('<p class="muted">No nodes in <code>map.md</code> yet. '
                     'Run a diagnosis session first.</p>')

    out = directory / "index.html"
    out.write_text(shell(title=f"{topic_title} — mastery", page_id=f"{slugify(args.topic)}/index",
                         crumb=f"<b>{html.escape(topic_title)}</b>", body="\n".join(parts),
                         progress=False), encoding="utf-8")
    print(f"wrote {out}  ({len(nodes)} nodes, {len(due)} due)")
    if args.open:
        webbrowser.open(out.resolve().as_uri())
    return 0


def cmd_review(args) -> int:
    cards = load_cards(args.topic)
    now = today()
    pool = cards if args.all else [c for c in cards if parse_due(c) <= now]
    pool.sort(key=lambda c: (parse_due(c), float(c.get("ease", 2.5))))
    if args.limit:
        pool = pool[: args.limit]

    topic_title = args.topic.replace("-", " ").title()
    slim = [{"id": c["id"], "front": c["front"], "back": c["back"],
             "concept": c.get("concept", ""), "type": c.get("type", "other")} for c in pool]

    labels = [(0, "blank"), (1, "recognised"), (2, "needed a hint"),
              (3, "effortful"), (4, "slight pause"), (5, "instant")]
    grades = "".join(
        f'<button class="grade" data-score="{s}"><div class="g">{s}</div><div class="l">{l}</div></button>'
        for s, l in labels
    )

    if not slim:
        body = (f'<h1>{html.escape(topic_title)} — review</h1>'
                '<p class="lede">Nothing due. Come back when the scheduler says so — '
                'reviewing early is easy, and easy retrieval is what doesn\'t build anything.</p>'
                '<div class="btn-row"><a class="btn ghost" href="index.html">Back to map</a></div>')
    else:
        body = f"""<h1>{html.escape(topic_title)} — review</h1>
<p class="lede">Answer out loud <em>before</em> revealing. The effort of retrieval is
the thing that strengthens the memory — peeking early feels efficient and builds nothing.</p>
<div class="card-stage" data-cards>
  <div class="card-meta"></div>
  <div class="card-front"></div>
  <div class="card-back" style="display:none"></div>
</div>
<div class="btn-row" style="margin-bottom:14px">
  <button class="btn" data-show>Reveal answer <span class="small muted">(space)</span></button>
</div>
<div class="grades" style="display:none">{grades}</div>
<div class="locked" data-cards-done>
  <h2>Done</h2>
  <p data-cards-summary></p>
  <p class="small muted">Paste this back to your tutor so the schedule updates —
  the intervals live on disk, not in this page.</p>
  <textarea class="export" readonly></textarea>
  <div class="btn-row">
    <button class="btn" data-copy>Copy for your tutor</button>
    <a class="btn ghost" href="index.html">Back to map</a>
  </div>
</div>"""

    out = pages_dir(args.topic) / "review.html"
    crumb = f'<a href="index.html">{html.escape(topic_title)}</a> &nbsp;/&nbsp; <b>Review</b>'
    out.write_text(shell(title=f"Review — {topic_title}", page_id=f"{slugify(args.topic)}/review",
                         crumb=crumb, body=body, cards=slim, progress=False), encoding="utf-8")
    print(f"wrote {out}  ({len(slim)} cards)")
    if args.open:
        webbrowser.open(out.resolve().as_uri())
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="render.py", description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)

    def common(p):
        p.add_argument("--topic", required=True)
        p.add_argument("--open", action="store_true", help="open in the browser when done")
        return p

    lesson = common(sub.add_parser("lesson", help="render a concept lesson page"))
    lesson.add_argument("--concept", required=True)
    lesson.add_argument("--content", required=True, help="path to the HTML body fragment")
    lesson.add_argument("--title")
    lesson.add_argument("--lede", help="one-sentence framing under the title")
    lesson.set_defaults(func=cmd_lesson)

    common(sub.add_parser("dash", help="render the topic dashboard from map.md")).set_defaults(func=cmd_dash)

    review = common(sub.add_parser("review", help="render the flashcard reviewer"))
    review.add_argument("--limit", type=int, default=12)
    review.add_argument("--all", action="store_true")
    review.set_defaults(func=cmd_review)

    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
