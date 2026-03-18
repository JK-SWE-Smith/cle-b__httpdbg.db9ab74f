# -*- coding: utf-8 -*-
import os
import runpy
import sys
import traceback

from httpdbg.log import logger


def run_script(argv: list[str]) -> None:

    if len(argv) == 0:
        exit("script mode - error - python file required, but none set")
