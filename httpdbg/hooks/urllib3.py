from collections.abc import Callable
from contextlib import contextmanager
from typing import Generator

from httpdbg.hooks.utils import getcallargs
from httpdbg.hooks.utils import decorate
from httpdbg.hooks.utils import undecorate
from httpdbg.initiator import httpdbg_initiator
from httpdbg.records import HTTPRecords


def set_hook_for_urllib3(records: HTTPRecords, method: Callable):
    def hook(*args, **kwargs):
        initiator_and_group = None
        try:
            with httpdbg_initiator(
                records, method, *args, **kwargs
            ) as initiator_and_group:
                ret = method(*args, **kwargs)
            return ret
        except Exception as ex:
            callargs = getcallargs(method, *args, **kwargs)

            if "url" in callargs:
                if initiator_and_group:
                    initiator, group, is_new = initiator_and_group
                    if is_new:
                        records.add_new_record_exception(
                            initiator, group, str(callargs["url"]), ex
                        )
            raise

    return hook


@contextmanager
def hook_urllib3(records: HTTPRecords) ->Generator[None, None, None]:
    """TODO: Implement this function"""
    import urllib3

    from urllib3 import PoolManager
    from urllib3 import request

    hooks = {}

    hooks[PoolManager.urlopen] = set_hook_for_urllib3(records, PoolManager.urlopen)
    hooks[request.RequestManager.request] = set_hook_for_urllib3(records, request.RequestManager.request)

    try:
        decorate(hooks)
        yield
    finally:
        undecorate(hooks)
