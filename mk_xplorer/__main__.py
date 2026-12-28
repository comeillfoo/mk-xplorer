#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
import sys
import os
import argparse
import pathlib
import io
import re


from typing import Generator, Iterable


SPLITTED_LONG_LINE = re.compile(r'^[^\\\n\r]*(\\\\)*\\$')
VAR_ASSIGNMENT = re.compile(r'^(.*)\s+(?:[\?+!]|:{1,3})?=\s+(.*)$')
RECIPE_PREFIX = '\t' # TODO: handle changes to .RECIPEPREFIX
IS_RULE_CTX = False
DEPS = {}
VARS = {}


def args_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        os.path.basename(__file__),
        description='Maps Linux kernel files to their configuration options',
        epilog='Licensed under MIT License.'
    )

    # Arguments:
    p.add_argument('target', type=pathlib.Path,
                   help='path to Makefile to parse')
    return p


def discover_build_files(kernel: pathlib.Path) -> set[pathlib.Path]:
    build_files = set()
    for pattern in ('Makefile', 'Kbuild', 'Makefile.*', 'Kbuild.*', '*.mk'):
        build_files.update(kernel.rglob(pattern))
    return build_files


def parse_condvar(expr: str) -> set[str]:
    targets = set()
    first, second = expr.split('-')
    targets.add(f'{first}.o')
    if second == 'm' or second == 'y':
        targets.add(f'{first}-{second}')
    else:
        targets.add(second)
    return targets


def parse_value(expr: str) -> list[str]:
    return expr.split()


def parse_logical_lines(lines: Iterable[str]):
    global DEPS, VARS, IS_RULE_CTX

    for i, line in enumerate(lines):
        print('{:2}\t{}'.format(i + 1, line))

        if not line: # skip empty lines
            continue

        # 5.1 Recipe Syntax
        # Each line in the recipe must start with a tab (or the first character
        # in the value of the .RECIPEPREFIX variable;
        if line[0] == RECIPE_PREFIX[0]:
            continue # TODO: handle recipe lines

        # TODO: handle directives

        mo = VAR_ASSIGNMENT.match(line)
        if mo is not None:
            var = mo.group(1).strip()
            val = mo.group(2).strip()
            hyphen = var.find('-')
            for obj in parse_value(val):
                if hyphen > 0:
                    DEPS[obj] = DEPS.get(obj, set()).union(parse_condvar(var))
                    continue
                VARS[var] = obj


def remove_comments(line: str) -> str:
    backslashes = 0
    pos = len(line)
    for i, c in enumerate(line):
        if c == '\\':
            backslashes += 1
        else:
            backslashes = 0
        if c == '#' and backslashes & 1 == 0:
            pos = i
            break
    return line[:pos]


def read_logical_line(lines: Iterable[str]) -> Generator[str, None, None]:
    logic_line = io.StringIO('', newline='')
    should_strip = False
    for line in lines:
        if should_strip:
            line = line.lstrip()

        if not SPLITTED_LONG_LINE.match(line):
            should_strip = False
            logic_line.write(line)
            yield logic_line.getvalue()
            logic_line.truncate(0)
            logic_line.seek(0)
        else:
            should_strip = True
            logic_line.write(line.removesuffix('\\').rstrip())
            logic_line.write(' ')


def parse_makefile(lines: list[str]):
    return parse_logical_lines(filter(None, map(
        remove_comments, read_logical_line(lines)
    )))


def main() -> int:
    args = args_parser().parse_args()
    if not args.target.exists():
        print('failed to map files to configuration options - unable to find sources at',
              args.target, file=sys.stderr)
        return 2 # ENOENT: No such file or directory

    makefile: pathlib.Path = args.target
    parse_makefile(makefile.read_text(encoding='utf-8').splitlines())
    print(DEPS)
    print(VARS)
    return 0


if __name__ == '__main__':
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print('Aborted!', file=sys.stderr)
        sys.exit(1)
