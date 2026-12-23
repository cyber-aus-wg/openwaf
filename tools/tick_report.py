#!/usr/bin/env python3
"""Report only: ticked tasks whose feature handoff names no evidence for them.

For each specs/*/tasks.md, lists every [X] task that no handoff line references with evidence.
A handoff line counts as evidence when it names the task (a whole identifier: T1 does not match T10) and also carries a path, a log or a test command (for example `tools/test.sh appliance`,
`evidence/...`, `tests/...`, `name.log`). The heuristic checks that a reference is written down; it
does not check that the reference supports the claim.

Read-only. Never writes, never changes an exit code: it always exits 0. It is not a gate.
"""
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True

TICKED = re.compile(r"^\s*- \[[xX]\] (T\d+)\b")
TASK_ID = re.compile(r"\bT\d+\b")
EVIDENCE = re.compile(
    r"evidence/|tools/test\.sh|\btests?/|[\w.-]+/[\w./-]+\.\w+"
    r"|\b[\w-]+\.(?:log|txt|json|html|py|sh|md|png|pem|csv|yaml|yml)\b"
)


def _ticked(tasks_text):
    return [m.group(1) for line in tasks_text.splitlines() if (m := TICKED.match(line))]


def _referenced(handoff_texts):
    found = set()
    for text in handoff_texts:
        for line in text.splitlines():
            if EVIDENCE.search(line):
                found.update(TASK_ID.findall(line))
    return found


def report(root):
    """Return {feature: [ticked task identifiers with no evidence reference]} for every feature."""
    result = {}
    for tasks in sorted(Path(root, "specs").glob("*/tasks.md")):
        feature_dir = tasks.parent
        ticked = _ticked(tasks.read_text(encoding="utf-8"))
        handoffs = [p.read_text(encoding="utf-8") for p in sorted(feature_dir.glob("handoff*.md"))]
        referenced = _referenced(handoffs)
        result[feature_dir.name] = [t for t in ticked if t not in referenced]
    return result


def main(root=None):
    root = Path(root) if root is not None else Path(__file__).resolve().parent.parent
    gaps = report(root)
    total = 0
    for feature, ids in gaps.items():
        if not ids:
            continue
        total += len(ids)
        print(f"{feature}: {len(ids)} ticked task(s) with no evidence reference in the handoff")
        print("  " + ", ".join(ids))
    print(f"Tick report (report only, exit 0): {total} ticked task(s) without an evidence reference")
    return 0


if __name__ == "__main__":
    sys.exit(main())
