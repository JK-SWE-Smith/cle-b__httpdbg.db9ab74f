# -*- coding: utf-8 -*-
from collections.abc import Callable
import inspect
import typing
from typing import Any

from httpdbg.log import logger

if typing.TYPE_CHECKING:
    from httpdbg.records import HTTPRecords


def getcallargs(original_method, *args, **kwargs):
    """TODO: Implement this function"""
    return inspect.getcallargs(original_method, *args, **kwargs)


def decorate(records: "HTTPRecords", method: Callable, hook: Callable):
    ori = method
    method = hook(records, method)
    method.__httpdbg__ = ori  # type: ignore[attr-defined]
    return method


def undecorate(method: Callable):
    return method.__httpdbg__  # type: ignore[attr-defined]
