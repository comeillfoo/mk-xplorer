#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Makefile/Kbuild preprocessor
"""
import io
import re


from typing import Iterable, Generator


from mk_xplorer import stringio_clear


SPLITTED_LONG_LINE = re.compile(r'^[^\\\n\r]*(\\\\)*\\$')


def read_logical_line(lines: Iterable[str]) -> Generator[str, None, None]:
    """Yields full logical lines in Makefile

    :param lines: sequence of Makefile lines
    :type lines: str...

    :return: full logical line
    :rtype: str...
    """
    logic_line = io.StringIO('', newline='')
    should_strip = False
    for line in lines:
        if should_strip:
            line = line.lstrip()

        if not SPLITTED_LONG_LINE.match(line):
            should_strip = False
            logic_line.write(line)
            yield logic_line.getvalue()
            stringio_clear(logic_line)
        else:
            should_strip = True
            logic_line.write(line.removesuffix('\\').rstrip())
            logic_line.write(' ')

    line = logic_line.getvalue()
    if len(line) > 0:
        yield line[:-1]


# TODO: protect from removing comments in recipes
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


def preprocess(lines: Iterable[str]) -> list[str]:
    return list(filter(None, map(remove_comments, read_logical_line(lines))))
