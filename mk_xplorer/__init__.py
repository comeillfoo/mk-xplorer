#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
import io
import pathlib


version = '0.0.1'


def discover_build_files(kernel: pathlib.Path) -> set[pathlib.Path]:
    build_files = set()
    for pattern in ('Makefile', 'Kbuild', 'Makefile.*', 'Kbuild.*', '*.mk'):
        build_files.update(kernel.rglob(pattern))
    return build_files


def stringio_clear(buf: io.StringIO):
    buf.truncate(0)
    buf.seek(0)
