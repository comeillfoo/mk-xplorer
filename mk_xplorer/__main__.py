#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
import sys
import os
import argparse
import pathlib


from mk_xplorer.preproc import preprocess
from mk_xplorer.lexer import tokenize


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


def main() -> int:
    args = args_parser().parse_args()
    if not args.target.exists():
        print('failed to map files to configuration options - unable to find sources at',
              args.target, file=sys.stderr)
        return 2 # ENOENT: No such file or directory

    makefile: pathlib.Path = args.target
    lines = makefile.read_text('utf-8').splitlines()

    # preprocess
    lines = preprocess(lines)
    print('\n'.join(lines))
    print('========[ cut here ]========')

    # tokenize
    tokens = list(tokenize(lines))
    print(tokens)
    print('========[ cut here ]========')
    return 0


if __name__ == '__main__':
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print('Aborted!', file=sys.stderr)
        sys.exit(1)
