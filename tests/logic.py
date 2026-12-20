#!/usr/bin/env python3
"""Tests the logic as ordinary Rust, with the contracts taken out. That needs rustc, and not Rattle.

It runs the unit tests, and then compares the program as tests/differential.py does, which also gets any further
arguments. With --bugs it plants each bug of tests/bugs.py too, and requires that one of both finds it.
"""

import argparse
import concurrent.futures
import os
import pathlib
import re
import subprocess
import sys
import tempfile

from bugs import BUGS

CRATE = "coiltile"
USES = "coilmend"
# A bug may make a loop endless, so a program with one gets 2 GiB of memory and 60 seconds.
LIMITS = ("prlimit", "--as=2147483648", "--cpu=60")
ROOT = pathlib.Path(__file__).resolve().parent.parent
CLAUSE = re.compile(r"\s*(ghost|requires|ensures)\b")
ATTRIBUTE = re.compile(r"\s*#!?\[(targets\(.*\)|total|partial)\]")


def plain(source):
    """The same code without clauses, which may take several lines, and without Rattle's own attributes."""
    kept, clause = [], ""
    for line in source.splitlines():
        if clause or CLAUSE.match(line):
            clause += line
            if "{" in clause and clause.count("{") == clause.count("}"):
                clause = ""
        elif not ATTRIBUTE.fullmatch(line):
            kept.append(re.sub(r"^(\s*#\[derive\(.*)\bDrop(, )?", r"\1", line))
    if clause:
        raise SystemExit(f"a clause doesn't end: {clause[:200]}")
    return "\n".join(kept) + "\n"


def rustc(folder, *arguments):
    command = ["rustc", "--edition", "2024", "-O", "-C", "overflow-checks=on", *arguments]
    result = subprocess.run(command, cwd=folder, stderr=subprocess.PIPE, text=True)
    if result.returncode != 0:
        raise SystemExit(result.stderr)


def library(folder, name, sources, *arguments):
    """Writes the sources there, and gives the library."""
    folder.mkdir()
    for file, text in sources.items():
        (folder / file).with_suffix(".rs").write_text(text, encoding="utf-8")
    rustc(folder, "-C", "debug-assertions=on", "--crate-type", "rlib", "--crate-name", name, *arguments, "lib.rs")
    return folder / f"lib{name}.rlib"


def build(folder, sources, used):
    """Gives the program, and leaves the sources there."""
    crate = library(folder, CRATE, sources, "--extern", f"{USES}={used}")
    main = str(ROOT / "cli/src/main.rs")
    rustc(folder, "--crate-name", "cli", "--extern", f"{CRATE}={crate}", "-L", str(used.parent), main)
    return folder / "cli"


def unit(folder, used):
    """Builds the unit tests, and gives the program."""
    rustc(folder, "--test", "--crate-name", "unit", "--extern", f"{USES}={used}", "lib.rs")
    return [folder / "unit", "--quiet"]


def differential(program, *arguments, before=(), **options):
    return subprocess.run([*before, sys.executable, ROOT / "tests/differential.py", *arguments, program], **options)


def is_found(folder, sources, used, oracle, bug):
    name, old, new = bug
    if sources[name].count(old) != 1:
        raise SystemExit(f"{name} has to have this once: {old}")
    program = build(folder, {**sources, name: sources[name].replace(old, new)}, used)
    arguments = ["--oracle", oracle, "--seed", "1", "--cases", "200"]
    quiet = {"stdout": subprocess.DEVNULL, "stderr": subprocess.DEVNULL}
    if differential(program, *arguments, before=LIMITS, **quiet).returncode != 0:
        return True
    return subprocess.run([*LIMITS, *unit(folder, used)], **quiet).returncode != 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bugs", action="store_true")
    parser.add_argument("--jobs", type=int, default=os.cpu_count(), help="how many bugs to try at once")
    parser.add_argument("--oracle", required=True, type=os.path.abspath, help="the program that tests/oracle builds")
    options, rest = parser.parse_known_args()

    def sources_of(crate):
        return {path.name: plain(path.read_text(encoding="utf-8")) for path in (ROOT / crate / "src").glob("*.rt")}

    sources = sources_of(CRATE)

    with tempfile.TemporaryDirectory() as folder:
        work = pathlib.Path(folder)
        used = library(work / "used", USES, sources_of(USES))
        program = build(work / "plain", sources, used)
        # If the limits stopped the right program too, they would seem to find every bug.
        arguments = ["--oracle", options.oracle, "--seed", "1", "--cases", "200"]
        differential(program, *arguments, before=LIMITS, stdout=subprocess.DEVNULL, check=True)
        subprocess.run([*LIMITS, *unit(work / "plain", used)], check=True)
        differential(program, "--oracle", options.oracle, *rest, check=True)
        if not options.bugs:
            return
        with concurrent.futures.ThreadPoolExecutor(options.jobs) as pool:
            found = list(pool.map(lambda it: is_found(work / f"bug-{it[0]}", sources, used, options.oracle, it[1]), enumerate(BUGS)))
    for (name, old, new), is_caught in zip(BUGS, found, strict=True):
        if not is_caught:
            print(f"nothing finds this bug in {name}:\n  {old}\n  {new}", file=sys.stderr)
    if not all(found):
        sys.exit(1)
    print(f"{len(BUGS)} planted bugs are found")


if __name__ == "__main__":
    main()
