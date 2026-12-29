#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
import io


from typing import Iterable, Generator
from dataclasses import dataclass


from mk_xplorer import stringio_clear


RECIPE_PREFIX = '\t'


@dataclass
class Token:
    text: str = ''
    row: int = 0
    column: int = 0


def process(lexeme: str, row: int, end: int) -> Token:
    column = end - len(lexeme)
    match lexeme:
        case '-include':
            pass
        case 'include':
            pass
        case 'define':
            pass
        case 'endef':
            pass
        case 'ifeq':
            pass
        case 'ifneq':
            pass
        case 'ifdef':
            pass
        case 'ifndef':
            pass
        case 'else':
            pass
        case 'endif':
            pass
        case ':::=':
            pass
        case '::=':
            pass
        case ':=':
            pass
        case '+=':
            pass
        case '?=':
            pass
        case '!=':
            pass
        case '=':
            pass
        case ':':
            pass
        case ';':
            pass
    # TODO: check recipe prefix
    return Token(lexeme, row, column)


def tokenize_line(line: str, row: int) -> Generator[Token, None, None]:
    lexeme = io.StringIO('', newline='')
    for column, c in enumerate(line):
        if not c.isspace():
            lexeme.write(c)
            continue
        yield process(lexeme.getvalue(), row, column)
        stringio_clear(lexeme)


def tokenize(lines: Iterable[str]) -> Generator[Token, None, None]:
    # TODO: immediately evaluate assignments to .RECIPEPREFIX
    for row, line in enumerate(lines):
        yield from tokenize_line(line, row)
