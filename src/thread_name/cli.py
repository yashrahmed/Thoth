"""CLI for thread title naming (`thread-name`).

The title prefix is `<agent name> | `, where the agent name comes from the
`**Agent name:** <name>` line in `<root>/AGENTS.md`. No such line means no prefix.

Subcommands:
- `validate` — report the agent name and resulting prefix
- `apply`    — return a title with the prefix applied once
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

from thoth_core import fail, resolve_root

AGENTS_FILE = "AGENTS.md"
PREFIX_SEPARATOR = " | "
AGENT_NAME_LINE = re.compile(r"^\*\*Agent name:\*\*[ \t]*(.*?)[ \t]*$", re.MULTILINE)


def load_agent_name(root: Path) -> str:
    """Return the agent name declared in AGENTS.md, or "" if absent; exit if declared but empty."""
    path = root / AGENTS_FILE
    if not path.exists():
        return ""
    match = AGENT_NAME_LINE.search(path.read_text(encoding="utf-8"))
    if match is None:
        return ""
    if not match.group(1):
        fail(f"{AGENTS_FILE} has an empty **Agent name:** line")
    return match.group(1)


def load_prefix(root: Path) -> str:
    name = load_agent_name(root)
    return f"{name}{PREFIX_SEPARATOR}" if name else ""


def apply_prefix_once(title: str, prefix: str) -> str:
    clean_title = title.strip()
    bare = prefix.strip()
    if not bare:
        return clean_title
    if clean_title.lower().startswith(bare.lower()):
        # Restore the canonical prefix casing without doubling it
        rest = clean_title[len(bare) :].lstrip(" ")
        return f"{prefix}{rest}" if rest else bare
    return f"{prefix}{clean_title}"


def cmd_validate(root: Path, _args: argparse.Namespace) -> None:
    name = load_agent_name(root)
    print(json.dumps({"ok": True, "agent_name": name or None, "title_prefix": load_prefix(root)}, ensure_ascii=False))


def cmd_apply(root: Path, args: argparse.Namespace) -> None:
    if not args.title.strip():
        fail("--title must not be empty")
    prefix = load_prefix(root)
    print(json.dumps({"ok": True, "title": apply_prefix_once(args.title, prefix), "title_prefix": prefix}, ensure_ascii=False))


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="thread-name", description="Thread title naming: agent-name prefix from AGENTS.md.")
    p.add_argument("--root", help="Instance root directory (default: current working directory).")
    sub = p.add_subparsers(dest="cmd", required=True)

    sub.add_parser("validate", help="Report the agent name and title prefix from AGENTS.md.")

    ap = sub.add_parser("apply", help="Apply the agent-name prefix once.")
    ap.add_argument("--title", required=True, help="Composed title, with or without the prefix.")

    return p


def main(argv: list[str] | None = None) -> None:
    args = build_parser().parse_args(argv)
    root = resolve_root(args.root, "thread-name", allow_worktree=True)
    {"validate": cmd_validate, "apply": cmd_apply}[args.cmd](root, args)


if __name__ == "__main__":
    main()
