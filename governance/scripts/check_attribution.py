#!/usr/bin/env python3
"""Fail when a commit message, PR title or PR body credits an AI tool.

SHARED TEMPLATE FILE. Copy it unchanged into other repos.

Usage:
    check_attribution.py FILE   check one commit message file (commit-msg hook)
    check_attribution.py --pr   check the PR title, body and commits (CI)
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from pathlib import Path

AI_TOOLS = (
    r"claude|anthropic|copilot|chatgpt|openai|gpt|gemini|codex|cursor|aider|devin"
)
RULES: tuple[tuple[str, re.Pattern[str]], ...] = (
    (
        "Co-Authored-By trailer for an AI tool",
        re.compile(rf"^\s*co-authored-by:.*({AI_TOOLS})", re.I | re.M),
    ),
    (
        "'Generated with/by' line naming an AI tool",
        re.compile(rf"generated\s+(with|by)\b.*({AI_TOOLS})", re.I),
    ),
    (
        "AI session link or trailer",
        re.compile(r"claude\.ai/code|^\s*claude-session:", re.I | re.M),
    ),
    ("AI vendor no-reply address", re.compile(r"noreply@anthropic\.com", re.I)),
    ("AI attribution marker", re.compile(r"claude-projects-attribution|🤖")),
    ("'Requested by' line", re.compile(r"^\s*[_*]*requested\s+by\b", re.I | re.M)),
)


def find_violations(text: str) -> list[str]:
    """Return the names of the attribution rules that `text` breaks."""
    return [name for name, pattern in RULES if pattern.search(text)]


def _git_log(base: str, head: str) -> list[str]:
    """Return the full message of every commit in base..head."""
    out = subprocess.run(  # noqa: S603
        ["git", "log", "--format=%B%x00", f"{base}..{head}"],  # noqa: S607
        capture_output=True,
        text=True,
        check=True,
    ).stdout
    return [m for m in out.split("\0") if m.strip()]


def pr_texts() -> dict[str, str]:
    """Collect the PR title, body and commit messages from the CI event."""
    event = json.loads(Path(os.environ["GITHUB_EVENT_PATH"]).read_text())
    pr = event["pull_request"]
    texts = {"PR title": pr.get("title") or "", "PR body": pr.get("body") or ""}
    base, head = pr["base"]["sha"], pr["head"]["sha"]
    for i, message in enumerate(_git_log(base, head), 1):
        texts[f"commit {i}"] = message
    return texts


def main(argv: list[str]) -> int:
    """Check the given source and print every violation."""
    if argv == ["--pr"]:
        texts = pr_texts()
    elif len(argv) == 1 and not argv[0].startswith("-"):
        texts = {argv[0]: Path(argv[0]).read_text()}
    else:
        print(__doc__)
        return 2
    failed = False
    for where, text in texts.items():
        for name in find_violations(text):
            failed = True
            print(f"{where}: {name}")
    if failed:
        print(
            "\nNo AI attribution in commits or PRs: remove the lines above "
            "(CLAUDE.md, 'No AI attribution')."
        )
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
