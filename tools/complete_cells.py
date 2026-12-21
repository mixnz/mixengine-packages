#!/usr/bin/env python3
"""Find the versions that are published short of a cell, and run the build that fills it.

The README holds one table per kind: a row per major, a column per operating system and
architecture, and a tick where the cell exists. That table is the contract. A release is built by
one leg per cell, and a leg that is cancelled (a macOS runner that never arrived), fails, or finds
nothing to pack yet (exit 75: upstream tagged the release before the publisher packaged it) leaves
the release published without that cell. The version stays installable on the other systems, which
is why nothing here *blocks* a release; the failure to avoid is nobody noticing the hole.

    python3 tools/complete_cells.py             # list every release short of a promised cell
    python3 tools/complete_cells.py --dispatch  # and run the fill build for those that can use one

Exit status is 1 while any cell is missing, so a scheduled run goes red and says which.

**What dispatching does and does not do.** The build runs with ``release`` and ``fill`` on, so the
cells the release already has are kept as published and only the missing ones are uploaded. It
dispatches a version only when its last build did not finish cleanly or there has never been one: a
build that *succeeded* and still left the cell empty means the publisher has nothing for it (the leg
exited 75), and running it again every week would only repeat the answer. Those are reported, with
the README's way out: change the tick to a dash.

Python 3 stdlib only.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path

README = Path(__file__).resolve().parent.parent / "README.md"

# README heading -> the kind the manifests state, where lower-casing the heading is not enough.
KINDS = {"node.js": "node", "apache httpd": "httpd", "postgresql": "postgres"}

OPERATING_SYSTEMS = ("macos", "linux", "windows")

# The name of the input that takes the version, where it is not ``version``.
VERSION_INPUT = {"php": "branch", "mariadb": "versions", "mysql": "versions", "postgres": "versions"}

Cell = tuple[str, str]


def parts(version: str) -> tuple[int, ...]:
    """The numbers of a version, in order; ``21.0.5+11`` and ``2026.10.08`` both work."""
    return tuple(int(piece) for piece in re.findall(r"\d+", version))


def contract(text: str) -> dict[str, dict[tuple[int, ...], set[Cell]]]:
    """``{kind: {row numbers: {(os, arch), ...}}}`` read out of the README's tables."""
    found: dict[str, dict[tuple[int, ...], set[Cell]]] = {}
    kind = None
    columns: list[Cell | None] = []
    for line in text.splitlines():
        heading = re.match(r"^###\s+\[?([^\]\n]+?)\]?(?:\(.*\))?\s*$", line)
        if heading:
            name = heading.group(1).strip().lower()
            kind = KINDS.get(name, name)
            columns = []
            continue
        if line.startswith("## "):
            kind = None
            continue
        if kind is None or not line.startswith("|"):
            continue
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if cells[0] == "Version":
            columns = []
            for title in cells[1:]:
                pieces = title.lower().split()
                ok = len(pieces) == 2 and pieces[0] in OPERATING_SYSTEMS
                columns.append((pieces[0], pieces[1]) if ok else None)
            continue
        row = re.match(r"^\*\*([^*]+)\*\*$", cells[0])
        if not row or not columns:
            continue
        expected = {column for column, mark in zip(columns, cells[1:]) if column and "✅" in mark}
        found.setdefault(kind, {})[parts(row.group(1))] = expected
    return found


def promised(rows: dict[tuple[int, ...], set[Cell]], version: str) -> set[Cell] | None:
    """The cells the longest row that *version* falls under promises; ``None`` without a row."""
    numbers = parts(version)
    matching = [row for row in rows if numbers[: len(row)] == row]
    return rows[max(matching, key=len)] if matching else None


def cells_of(tag: str, assets: set[str]) -> set[Cell]:
    """The cells a release holds, read from the names of its manifest assets."""
    pattern = re.compile(rf"^{re.escape(tag)}-(macos|linux|windows)-(x86_64|aarch64)\..+\.json$")
    found: set[Cell] = set()
    for name in assets:
        match = pattern.match(name)
        if match:
            found.add((match.group(1), match.group(2)))
    return found


def audit(releases: dict[str, set[str]], rules) -> dict[str, set[Cell]]:
    """``{tag: missing cells}`` for every release short of something its README row promises."""
    short: dict[str, set[Cell]] = {}
    for tag, assets in sorted(releases.items()):
        kind, _, version = tag.partition("-")
        if kind not in rules:
            continue
        wanted = promised(rules[kind], version)
        if wanted is None:
            continue
        missing = wanted - cells_of(tag, assets)
        if missing:
            short[tag] = missing
    return short


def gh(*arguments: str) -> str:
    result = subprocess.run(["gh", *arguments], capture_output=True, text=True, encoding="utf-8")
    if result.returncode != 0:
        raise SystemExit(f"gh {' '.join(arguments[:3])} exited {result.returncode}\n"
                         f"{result.stderr.strip()}")
    return result.stdout


def published() -> dict[str, set[str]]:
    """``{tag: asset names}`` for every release of this repository, in one paginated call."""
    out = gh("api", "--paginate", "repos/{owner}/{repo}/releases",
             "--jq", '.[] | {tag: .tag_name, assets: [.assets[].name]}')
    found: dict[str, set[str]] = {}
    for line in out.splitlines():
        if line.strip():
            record = json.loads(line)
            found[record["tag"]] = set(record["assets"])
    return found


def last_build(kind: str, version: str) -> tuple[str, str] | None:
    """``(status, conclusion)`` of the newest release build for *version*, or ``None``.

    A build dispatched without ``release`` publishes nothing and says so in its title, so it says
    nothing about whether a release got its cells.
    """
    out = gh("run", "list", "--workflow", f"build-{kind}.yml", "--limit", "100",
             "--json", "displayTitle,status,conclusion")
    for run in json.loads(out):
        title = run["displayTitle"]
        if "(no release)" in title or not title.startswith(f"build {kind} "):
            continue
        if version in title[len(f"build {kind} "):].split(","):
            return run["status"], run["conclusion"] or ""
    return None


def should_dispatch(latest: tuple[str, str] | None) -> tuple[bool, str]:
    """Whether to run the fill build, and the reason, given how the last build went."""
    if latest is None:
        return True, "never built by a release run"
    status, conclusion = latest
    if status != "completed":
        return False, "a build is still running"
    if conclusion == "success":
        return False, "its last build succeeded and left the cell empty: the publisher has nothing for it"
    return True, f"its last build ended {conclusion or 'without a result'}"


def dispatch(kind: str, version: str) -> None:
    field = VERSION_INPUT.get(kind, "version")
    gh("workflow", "run", f"build-{kind}.yml", "-f", f"{field}={version}",
       "-f", "release=true", "-f", "fill=true")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--readme", type=Path, default=README)
    parser.add_argument("--dispatch", action="store_true",
                        help="run the fill build for every release that can use one")
    parser.add_argument("--max-dispatch", type=int, default=12,
                        help="most builds to start in one run; the rest wait for the next")
    args = parser.parse_args(argv)

    rules = contract(args.readme.read_text(encoding="utf-8"))
    short = audit(published(), rules)

    started = 0
    lines = []
    for tag, missing in short.items():
        kind, _, version = tag.partition("-")
        names = ", ".join(f"{os_name}/{arch}" for os_name, arch in sorted(missing))
        action = ""
        if args.dispatch:
            wanted, reason = should_dispatch(last_build(kind, version))
            if wanted and started < args.max_dispatch:
                dispatch(kind, version)
                started += 1
                action = f"dispatched fill build ({reason})"
            elif wanted:
                action = f"waiting for the next run ({reason})"
            else:
                action = f"not dispatched: {reason}"
        print(f"::warning::{tag} is missing {names}" + (f" — {action}" if action else ""))
        lines.append(f"| `{tag}` | {names} | {action} |")

    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary and lines:
        with open(summary, "a", encoding="utf-8") as handle:
            handle.write("| Release | Missing cells | Action |\n| --- | --- | --- |\n")
            handle.write("\n".join(lines) + "\n")
    print(f"{len(short)} release(s) short of a cell; {started} fill build(s) dispatched")
    if short:
        print("A cell the publisher has nothing for can be declared empty by changing its tick to a "
              "dash in the README.")
    return 1 if short else 0


if __name__ == "__main__":
    sys.exit(main())
