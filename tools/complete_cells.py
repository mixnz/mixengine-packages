#!/usr/bin/env python3
"""Refuse to publish a version that is missing a cell its row of the README promises.

The README holds one table per kind: a row per major, a column per operating system and
architecture, and a tick where the cell exists. That table is the contract. A build workflow packs
every cell on its own runner, and a leg that has nothing to pack (exit 75, the publisher has not
caught up yet) or that is cancelled used to leave a hole nobody was told about: the release job
published whatever arrived. ``postgres-18.7`` went out with two of its five cells that way.

Run between download-artifact and the upload loop, beside ``no_clobber.py``:

    python3 tools/complete_cells.py incoming

A cell counts as present when it is in ``incoming`` *or* already attached to the version's release,
so a later run can fill what an earlier one left out. A version whose major has no row in the README
only warns: the table is stale there, which is for a person to fix, not a reason to block.

Nothing is uploaded when it refuses, so a refused run leaves every release exactly as it was. To
declare a cell empty on purpose, change its tick to a dash in the README.

Python 3 stdlib only.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import no_clobber  # noqa: E402  — sibling, and this directory is not importable as a package

README = Path(__file__).resolve().parent.parent / "README.md"

# README heading -> the kind the manifests state, where lower-casing the heading is not enough.
KINDS = {"node.js": "node", "apache httpd": "httpd", "postgresql": "postgres"}

OPERATING_SYSTEMS = {"macos": "macos", "linux": "linux", "windows": "windows"}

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
                columns.append((OPERATING_SYSTEMS[pieces[0]], pieces[1]) if ok else None)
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


def arrived(incoming: Path) -> dict[str, set[Cell]]:
    """``{tag: {(os, arch), ...}}`` for every manifest the download left in *incoming*."""
    found: dict[str, set[Cell]] = {}
    for manifest in sorted(incoming.glob("*.json")):
        stated = json.loads(manifest.read_text(encoding="utf-8"))
        tag = f"{stated['kind']}-{stated['version']}"
        found.setdefault(tag, set()).add((stated["os"], stated["arch"]))
    return found


def attached(tag: str, existing=no_clobber.published) -> set[Cell]:
    """The cells *tag*'s release already holds, read from its manifest asset names."""
    pattern = re.compile(rf"^{re.escape(tag)}-(macos|linux|windows)-(x86_64|aarch64)\..+\.json$")
    found: set[Cell] = set()
    for name in existing(tag):
        match = pattern.match(name)
        if match:
            found.add((match.group(1), match.group(2)))
    return found


def gaps(plan: dict[str, set[Cell]], rules, existing=no_clobber.published):
    """``({tag: missing cells}, [tags with no row])`` — what would be published short."""
    short: dict[str, set[Cell]] = {}
    unknown: list[str] = []
    for tag, cells in sorted(plan.items()):
        kind, _, version = tag.partition("-")
        wanted = promised(rules.get(kind, {}), version)
        if wanted is None:
            unknown.append(tag)
            continue
        missing = wanted - cells - attached(tag, existing)
        if missing:
            short[tag] = missing
    return short, unknown


def main(argv: list[str] | None = None, existing=no_clobber.published) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("incoming", type=Path)
    parser.add_argument("--readme", type=Path, default=README)
    args = parser.parse_args(argv)

    rules = contract(args.readme.read_text(encoding="utf-8"))
    short, unknown = gaps(arrived(args.incoming), rules, existing)
    for tag in unknown:
        print(f"::warning::{tag} falls under no row of the README, so its cells were not checked")
    for tag, missing in short.items():
        names = ", ".join(f"{os}/{arch}" for os, arch in sorted(missing))
        print(f"::error::{tag} is missing {names}")
    if short:
        print("Nothing was uploaded. A cell is missing when its leg was cancelled, failed, or found "
              "nothing to pack yet (exit 75: upstream tagged the release before the publisher "
              "packaged it). Run the workflow again for that version once every leg can finish. If "
              "the cell is meant to be empty, change its tick to a dash in the README.")
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
