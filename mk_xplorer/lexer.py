#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
import re


from typing import Iterable, Generator
from enum import IntEnum, auto
from dataclasses import dataclass


RECIPE_PREFIX = '\t'


class TokenType(IntEnum):
    EOF = 0
    KEYWORD = auto()
    SYMBOL = auto()
    RECIPE_PREFIX = auto()
    RECIPE_LINE = auto()
    IDENT = auto()


@dataclass
class Token:
    token_type: TokenType
    lexeme: str = ''
    row: int = 0
    column: int = 0


SYMBOLS = [ ':::=', '::=', ':=', '+=', '!=', '?=', '=', ':', ';', '$', '(', ')',
           '{', '}', ',', '%', '*', '@', '|', '<' ]

KEYWORDS = [ '-include', 'include', 'define', 'endef', 'ifeq', 'ifneq', 'ifdef',
            'ifndef', 'else', 'endif' ]


IDENT_RGX = re.compile(r'^[A-Za-z0-9_./\+-]+')


def process(line: str, row: int, column: int) -> Token:
    mo = IDENT_RGX.match(line)
    if mo:
        lexeme = mo.group(0) 
        return Token(TokenType.IDENT, lexeme, row, column)

    for lexeme in KEYWORDS:
        if line.startswith(lexeme):
            return Token(TokenType.KEYWORD, lexeme, row, column)

    for lexeme in SYMBOLS:
        if line.startswith(lexeme):
            return Token(TokenType.SYMBOL, lexeme, row, column)

    if line[0] == RECIPE_PREFIX[0]:
        return Token(TokenType.RECIPE_PREFIX, RECIPE_PREFIX[0], row, column)

    raise ValueError(line, row, column)


def tokenize_line(line: str, row: int) -> Generator[Token, None, None]:
    column = 0
    while column < len(line):
        while column < len(line) and line[column] == ' ':
            column += 1

        token = process(line[column:], row, column)
        yield token    
        column += len(token.lexeme)
        if token.token_type == TokenType.RECIPE_PREFIX:
            yield Token(TokenType.RECIPE_LINE, line[column:], row, column)
            break


def _tokenize(lines: Iterable[str]) -> Generator[Token, None, None]:
    for row, line in enumerate(lines):
        yield from tokenize_line(line, row)
        # append virtual tokens that mark end of the statement
        yield Token(TokenType.EOF, '\n', row, len(line))


def tokenize(lines: Iterable[str]) -> Generator[Token, None, None]:
    for token in _tokenize(lines):
        # TODO: immediately evaluate assignments to .RECIPEPREFIX
        yield token
