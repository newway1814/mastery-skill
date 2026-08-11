#!/usr/bin/env python3
"""Spaced-repetition scheduler and vault manager for the `mastery` skill.

Stdlib only. The scheduler owns all date math so intervals don't drift --
a drifted schedule is worse than no schedule, because it's still trusted.

Usage:
    mastery.py init   --topic <slug>
    mastery.py add    --topic <slug> --front "..." --back "..." [--concept X] [--type T]
    mastery.py due    --topic <slug> [--limit N] [--all]
    mastery.py grade  --topic <slug> --id <card-id> --score 0-5
    mastery.py status --topic <slug>
    mastery.py topics
"""

from __future__ import annotations

import argparse
import json
import os
import re
import secrets
import sys
from datetime import date, timedelta
from pathlib import Path

DEFAULT_ROOT = Path.home() / ".claude" / "mastery"

# Card text is user-authored and routinely contains unicode; a Windows console
# defaulting to cp1252 would otherwise crash mid-review. Output stays ASCII.
for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):  # pragma: no cover - non-standard stream
        pass

# SM-2 constants.
MIN_EASE = 1.3
DEFAULT_EASE = 2.5
LAPSE_INTERVAL = 1  # days; a failed card comes back tomorrow
FIRST_INTERVAL = 1
SECOND_INTERVAL = 3

CARD_TYPES = ("quantity", "discrimination", "failure-mode", "mechanism", "other")


# --------------------------------------------------------------------------
# paths
# --------------------------------------------------------------------------


def vault_root() -> Path:
    """Resolve the vault root, honouring `vault_root:` in config.md."""
    env = os.environ.get("MASTERY_VAULT")
    if env:
        return Path(env).expanduser()

    config = DEFAULT_ROOT / "config.md"
    if config.is_file():
        match = re.search(
            r"^\s*vault_root\s*:\s*(.+?)\s*$",
            config.read_text(encoding="utf-8"),
            re.MULTILINE,
        )
        if match:
            return Path(match.group(1)).expanduser()
    return DEFAULT_ROOT


def topic_dir(topic: str) -> Path:
    return vault_root() / slugify(topic)


def cards_path(topic: str) -> Path:
    return topic_dir(topic) / "cards.jsonl"


def slugify(text: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", text.strip().lower()).strip("-")
    return slug or "topic"


# --------------------------------------------------------------------------
# card i/o
# --------------------------------------------------------------------------


def load_cards(topic: str) -> list[dict]:
    path = cards_path(topic)
    if not path.is_file():
        return []
    cards = []
    for lineno, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        line = line.strip()
        if not line:
            continue
        try:
            cards.append(json.loads(line))
        except json.JSONDecodeError as exc:
            print(f"warning: skipping malformed line {lineno} in {path}: {exc}", file=sys.stderr)
    return cards


def save_cards(topic: str, cards: list[dict]) -> None:
    path = cards_path(topic)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".jsonl.tmp")
    with tmp.open("w", encoding="utf-8") as handle:
        for card in cards:
            handle.write(json.dumps(card, ensure_ascii=False) + "\n")
    tmp.replace(path)


def today() -> date:
    return date.today()


def parse_due(card: dict) -> date:
    try:
        return date.fromisoformat(card.get("due", ""))
    except ValueError:
        return today()


# --------------------------------------------------------------------------
# SM-2
# --------------------------------------------------------------------------


def schedule(card: dict, score: int) -> dict:
    """Apply SM-2 to `card` given a 0-5 recall score. Mutates and returns it."""
    ease = float(card.get("ease", DEFAULT_EASE))
    reps = int(card.get("reps", 0))
    interval = int(card.get("interval", 0))

    if score < 3:
        # Lapse: the card comes back tomorrow and the run of successes resets.
        card["lapses"] = int(card.get("lapses", 0)) + 1
        reps = 0
        interval = LAPSE_INTERVAL
    else:
        if reps == 0:
            interval = FIRST_INTERVAL
        elif reps == 1:
            interval = SECOND_INTERVAL
        else:
            interval = max(1, round(interval * ease))
        reps += 1

    # Ease drifts with performance in both directions, floored so a card can
    # never collapse into a permanent daily nag.
    ease = ease + (0.1 - (5 - score) * (0.08 + (5 - score) * 0.02))
    card["ease"] = round(max(MIN_EASE, ease), 3)
    card["reps"] = reps
    card["interval"] = interval
    card["due"] = (today() + timedelta(days=interval)).isoformat()
    card["last_score"] = score
    card["last_reviewed"] = today().isoformat()
    card["review_count"] = int(card.get("review_count", 0)) + 1
    return card


# --------------------------------------------------------------------------
# commands
# --------------------------------------------------------------------------


def cmd_init(args) -> int:
    directory = topic_dir(args.topic)
    if directory.exists() and any(directory.iterdir()):
        print(f"Topic already exists: {directory}")
        return 0

    (directory / "notes").mkdir(parents=True, exist_ok=True)
    title = args.topic.replace("-", " ").title()
    stamp = today().isoformat()

    files = {
        "profile.md": (
            f"# Profile — {title}\n\n"
            "## Target\n"
            "Terminal behavior: \nWhy now: \nBudget: \nLevel target: \n\n"
            "## Background\n\n## Diagnosed\n\n## Calibration\n\n"
            "## Notes on how they learn\n"
        ),
        "map.md": (
            f"# Map — {title}\n\nFrontier: \n\n## Nodes\n\n## Done\n"
        ),
        "log.md": f"# Log — {title}\n",
        "cards.jsonl": "",
    }
    for name, body in files.items():
        path = directory / name
        if not path.exists():
            path.write_text(body, encoding="utf-8")

    print(f"Initialised {directory} on {stamp}")
    return 0


def cmd_add(args) -> int:
    directory = topic_dir(args.topic)
    if not directory.is_dir():
        print(f"No such topic: {args.topic}. Run `init` first.", file=sys.stderr)
        return 1

    cards = load_cards(args.topic)
    existing = {c.get("id") for c in cards}
    card_id = secrets.token_hex(2)
    while card_id in existing:
        card_id = secrets.token_hex(2)

    card = {
        "id": card_id,
        "concept": args.concept or "",
        "type": args.type,
        "front": args.front,
        "back": args.back,
        "due": today().isoformat(),
        "interval": 0,
        "ease": DEFAULT_EASE,
        "reps": 0,
        "lapses": 0,
        "created": today().isoformat(),
    }
    cards.append(card)
    save_cards(args.topic, cards)
    print(f"Added card {card_id} ({len(cards)} total)")
    return 0


def cmd_due(args) -> int:
    cards = load_cards(args.topic)
    if not cards:
        print(f"No cards yet for {args.topic}.")
        return 0

    now = today()
    pool = cards if args.all else [c for c in cards if parse_due(c) <= now]
    # Most overdue first, then weakest ease -- the cards that need the work.
    pool.sort(key=lambda c: (parse_due(c), float(c.get("ease", DEFAULT_EASE))))
    total_due = len(pool)
    if args.limit:
        pool = pool[: args.limit]

    if not pool:
        nxt = min((parse_due(c) for c in cards), default=None)
        print(f"Nothing due. {len(cards)} cards total; next due {nxt}.")
        return 0

    print(f"{total_due} due ({len(cards)} total). Showing {len(pool)}.\n")
    for card in pool:
        overdue = (now - parse_due(card)).days
        flag = f"  [{overdue}d overdue]" if overdue > 0 else ""
        concept = card.get("concept") or "-"
        print(f"[{card['id']}] {concept} | {card.get('type', 'other')}{flag}")
        print(f"  Q: {card['front']}")
        print(f"  A: {card['back']}")
        print()
    print("Quiz these BEFORE showing the answer, then:")
    print(f"  mastery.py grade --topic {slugify(args.topic)} --id <id> --score 0-5")
    return 0


def cmd_grade(args) -> int:
    if args.batch:
        return _grade_batch(args)
    if args.id is None or args.score is None:
        print("need --id and --score, or --batch \"id=score id=score\"", file=sys.stderr)
        return 1
    if not 0 <= args.score <= 5:
        print("score must be 0-5", file=sys.stderr)
        return 1

    cards = load_cards(args.topic)
    for card in cards:
        if card.get("id") == args.id:
            schedule(card, args.score)
            save_cards(args.topic, cards)
            note = " (lapse — resets to tomorrow)" if args.score < 3 else ""
            print(
                f"{args.id}: score {args.score}{note} -> next due {card['due']} "
                f"(interval {card['interval']}d, ease {card['ease']})"
            )
            if card.get("lapses", 0) >= 2:
                concept = card.get("concept") or "this card"
                print(
                    f"  ! {concept} has lapsed {card['lapses']}x — the underlying node "
                    "is not solid. Demote it in map.md and re-teach."
                )
            return 0

    print(f"No card with id {args.id} in {args.topic}", file=sys.stderr)
    return 1


def _grade_batch(args) -> int:
    """Apply a whole review session at once: `id=score id=score ...`.

    This is the string the HTML reviewer hands back, so the page never has to
    own scheduling -- the queue on disk stays the single source of truth.
    """
    cards = load_cards(args.topic)
    index = {c.get("id"): c for c in cards}
    applied, missing, bad = 0, [], []
    lapsed_concepts = set()

    for token in re.split(r"[\s,]+", args.batch.strip()):
        if not token:
            continue
        card_id, _, raw = token.partition("=")
        if not raw.strip().lstrip("-").isdigit() or not 0 <= int(raw) <= 5:
            bad.append(token)
            continue
        card = index.get(card_id)
        if card is None:
            missing.append(card_id)
            continue
        score = int(raw)
        schedule(card, score)
        applied += 1
        if score < 3:
            lapsed_concepts.add(card.get("concept") or card_id)

    if applied:
        save_cards(args.topic, cards)
    print(f"Applied {applied} grade(s).")
    if bad:
        print(f"  ignored (bad format, want id=0-5): {', '.join(bad)}", file=sys.stderr)
    if missing:
        print(f"  unknown card id(s): {', '.join(missing)}", file=sys.stderr)
    if lapsed_concepts:
        print(f"  ! lapsed: {', '.join(sorted(lapsed_concepts))}")
        print("    Re-teach these rather than re-drilling the card.")
    return 0 if applied and not (bad or missing) else (0 if applied else 1)


def cmd_status(args) -> int:
    cards = load_cards(args.topic)
    directory = topic_dir(args.topic)
    print(f"Topic: {slugify(args.topic)}  ({directory})")
    if not cards:
        print("No cards yet.")
        return 0

    now = today()
    due = [c for c in cards if parse_due(c) <= now]
    # A lapse resets `reps`, so unseen cards are the ones never reviewed at all.
    new = [c for c in cards if int(c.get("review_count", 0)) == 0]
    mature = [c for c in cards if int(c.get("interval", 0)) >= 21]

    print(f"Cards: {len(cards)}  |  due now: {len(due)}  |  new: {len(new)}  |  mature (21d+): {len(mature)}")

    by_concept: dict[str, list[dict]] = {}
    for card in cards:
        by_concept.setdefault(card.get("concept") or "-", []).append(card)

    print("\nBy concept:")
    for concept, group in sorted(by_concept.items()):
        lapses = sum(int(c.get("lapses", 0)) for c in group)
        group_due = sum(1 for c in group if parse_due(c) <= now)
        avg = sum(int(c.get("interval", 0)) for c in group) / len(group)
        warn = "  ! shaky" if lapses >= 2 else ""
        print(f"  {concept:<28} {len(group):>2} cards | {group_due} due | avg {avg:.0f}d{warn}")

    weak = sorted(cards, key=lambda c: (-int(c.get("lapses", 0)), float(c.get("ease", DEFAULT_EASE))))
    weak = [c for c in weak if int(c.get("lapses", 0)) > 0][:5]
    if weak:
        print("\nWeakest cards — consider re-teaching the concept, not just re-drilling:")
        for card in weak:
            print(f"  [{card['id']}] {card.get('concept') or '-'} | {card.get('lapses')} lapses | {card['front'][:60]}")
    return 0


def cmd_topics(args) -> int:
    root = vault_root()
    if not root.is_dir():
        print(f"No vault at {root}. Run `init --topic <slug>` to start one.")
        return 0

    rows = []
    for directory in sorted(p for p in root.iterdir() if p.is_dir()):
        cards = load_cards(directory.name)
        due = sum(1 for c in cards if parse_due(c) <= today())
        rows.append((directory.name, len(cards), due))

    if not rows:
        print(f"No topics yet in {root}.")
        return 0

    print(f"Vault: {root}\n")
    for name, total, due in rows:
        marker = f"  <- {due} due" if due else ""
        print(f"  {name:<32} {total:>3} cards{marker}")
    return 0


# --------------------------------------------------------------------------


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="mastery.py", description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)

    def with_topic(p):
        p.add_argument("--topic", required=True, help="topic slug")
        return p

    with_topic(sub.add_parser("init", help="scaffold a topic")).set_defaults(func=cmd_init)

    add = with_topic(sub.add_parser("add", help="add a review card"))
    add.add_argument("--front", required=True, help="the question — demand production, not recognition")
    add.add_argument("--back", required=True)
    add.add_argument("--concept", default="", help="map.md node this belongs to")
    add.add_argument("--type", default="other", choices=CARD_TYPES)
    add.set_defaults(func=cmd_add)

    due = with_topic(sub.add_parser("due", help="list cards due for review"))
    due.add_argument("--limit", type=int, default=10)
    due.add_argument("--all", action="store_true", help="ignore due dates, show everything")
    due.set_defaults(func=cmd_due)

    grade = with_topic(sub.add_parser("grade", help="record a review result"))
    grade.add_argument("--id")
    grade.add_argument("--score", type=int, help="0-5, see references/vault.md")
    grade.add_argument("--batch", help='whole session at once: "a3f2=4 5735=2" '
                                       "-- paste straight from the HTML reviewer")
    grade.set_defaults(func=cmd_grade)

    with_topic(sub.add_parser("status", help="mastery and review overview")).set_defaults(func=cmd_status)

    sub.add_parser("topics", help="list all topics").set_defaults(func=cmd_topics)

    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
