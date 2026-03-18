# -*- coding: utf-8 -*-
import runpy
from unittest.mock import patch
import sys


def run_module(argv: list[str]) -> None:
    """TODO: Implement this function"""
    if not argv:
        return
    runpy.run_module(argv[0], run_name='__main__', argv=argv[1:] if len(argv) > 1 else [])
