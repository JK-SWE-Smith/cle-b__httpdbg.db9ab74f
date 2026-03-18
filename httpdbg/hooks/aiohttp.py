from collections.abc import Callable
from contextlib import contextmanager
from typing import Generator

from httpdbg.hooks.utils import getcallargs
from httpdbg.hooks.utils import decorate
from httpdbg.hooks.utils import undecorate
from httpdbg.initiator import httpdbg_initiator
from httpdbg.records import HTTPRecords


def set_hook_for_aiohttp_async(records: HTTPRecords, method: Callable):
    """TODO: Implement this function"""
    def wrapper(self, *args, **kwargs):
        callargs = getcallargs(method, self, *args, **kwargs)
        httpdbg_initiator(records, "aiohttp", callargs)
        return method(self, *args, **kwargs)

    async def async_wrapper(self, *args, **kwargs):
        callargs = getcallargs(method, self, *args, **kwargs)
        httpdbg_initiator(records, "aiohttp", callargs)
        return await method(self, *args, **kwargs)

    return async_wrapper


@contextmanager
def hook_aiohttp(records: HTTPRecords) -> Generator[None, None, None]:
    hooks = False
    try:
        import aiohttp

        aiohttp.ClientSession._request = decorate(
            records, aiohttp.ClientSession._request, set_hook_for_aiohttp_async
        )

        hooks = True
    except ImportError:
        pass

    yield

    if hooks:
        aiohttp.ClientSession._request = undecorate(aiohttp.ClientSession._request)
