#!/usr/bin/env python3
"""Compares the built program with qrcodegen, module by module, and has rqrr read each code.

The proofs are about MIR, and the front end that writes MIR is trusted. So this tests the executable. It also tests that
the specification is that of QR codes, and which mask is chosen, which no contract says.
"""

import argparse
import concurrent.futures
import os
import random
import re
import struct
import subprocess
import sys

SYMBOLS = b"0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ $%*+-./:"
# The longest texts of one level that fit in version 40, for digits, symbols and bytes.
LONGEST = [(7089, 4296, 2953), (5596, 3391, 2331), (3993, 2420, 1663), (3057, 1852, 1273)]
WORDS = ["https://example.com/", "Grüße", "你好", "\U0001f40d", "QR", "WIFI:S:net;T:WPA;P:pass;;", "0", "\n", " "]


def edges():
    for level, longest in enumerate(LONGEST):
        yield level, b""
        for letter, most in zip([b"7", b"Q", b"q"], longest):
            for size in (1, 2, 3, 4, most - 1, most, most + 1, 3 * most):
                yield level, letter * size
        # Each length is 5 percent less than the last, so that every version comes up. The levels take turns in what
        # they write, so that every version has digits, symbols and bytes.
        for i in range(180):
            kind = (i + level) % 3
            size = int(longest[kind] / 1.05**i)
            letters = [SYMBOLS[:10], SYMBOLS, b"aZ9 "][kind]
            yield level, bytes(letters[j * j % len(letters)] for j in range(size))
    # Which bytes are digits, and which are symbols.
    for byte in range(256):
        yield byte % 4, b"1%c2" % byte


def text(source):
    size = source.choice([8, 40, 200, 1000, 3000])
    size = source.randrange(size)
    match source.randrange(4):
        case 0:
            return bytes(source.choice(SYMBOLS[:10]) for _ in range(size))
        case 1:
            return bytes(source.choice(SYMBOLS) for _ in range(size))
        case 2:
            return source.randbytes(size)
        case _:
            return "".join(source.choice(WORDS) for _ in range(size // 8 + 1)).encode()


def answers(command, cases):
    data = b"".join(struct.pack("<BI", level, len(it)) + it for level, it in cases)
    output = subprocess.run(command, input=data, stdout=subprocess.PIPE, check=True).stdout
    at = 0
    for _ in cases:
        size = 2 + (4 * output[at] + 17) ** 2 if output[at] else 1
        yield output[at : at + size]
        at += size
    if at != len(output):
        sys.exit(f"{command[0]}: {len(output) - at} bytes too many")


def compare(program, oracle, cases):
    """The versions of all codes."""
    versions = []
    for (level, it), ours, theirs in zip(cases, answers([program, "--cases"], cases), answers([oracle], cases), strict=True):
        if ours != theirs:
            what = next((name for name, i in (("version", 0), ("mask", 1)) if ours[i : i + 1] != theirs[i : i + 1]), "module")
            sys.exit(f"another {what} at level {level} for {it!r}")
        versions.append(ours[0])
    return versions


def check_svg(program):
    """The picture has to show the same modules, with four light ones on each side."""
    for level, letter in enumerate("lmqh"):
        it = b"https://example.com/"
        svg = subprocess.run([program, letter], input=it, stdout=subprocess.PIPE, check=True).stdout.decode()
        dark = {(int(x), int(y)) for x, y in re.findall(r"M(\d+),(\d+)h1v1h-1z", svg)}
        answer = next(answers([program, "--cases"], [(level, it)]))
        side = 4 * answer[0] + 17
        modules = {(i % side + 4, i // side + 4) for i, is_dark in enumerate(answer[2:]) if is_dark}
        if dark != modules or f'viewBox="0 0 {side + 8} {side + 8}"' not in svg:
            sys.exit(f"the SVG at level {letter} shows something else")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("program")
    parser.add_argument("--oracle", required=True, help="the program that tests/oracle builds")
    parser.add_argument("--cases", type=int, default=2000)
    parser.add_argument("--seed", type=int, default=random.randrange(2**32))
    options = parser.parse_args()
    print(f"seed {options.seed}", flush=True)

    check_svg(options.program)
    source = random.Random(options.seed)
    cases = list(edges()) + [(source.randrange(4), text(source)) for _ in range(options.cases)]
    parts = [cases[i : i + 100] for i in range(0, len(cases), 100)]
    with concurrent.futures.ThreadPoolExecutor(os.cpu_count()) as pool:
        versions = [it for part in pool.map(lambda it: compare(options.program, options.oracle, it), parts) for it in part]
    print(f"{len(cases)} codes agree, of {len(set(versions) - {0})} versions, and rqrr reads them")


if __name__ == "__main__":
    main()
