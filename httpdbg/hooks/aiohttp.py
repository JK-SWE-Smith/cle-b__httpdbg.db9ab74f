from collections.abc import Callable
from contextlib import contextmanager
from typing import Generator

from httpdbg.hooks.utils import getcallargs
from httpdbg.hooks.utils import decorate
from httpdbg.hooks.utils import undecorate
from httpdbg.initiator import httpdbg_initiator
from httpdbg.records import HTTPRecords


def set_hook_for_aiohttp_async(records: HTTPRecords, method: Callable):
    async def hook(*args, **kwargs):
        initiator_and_group = None
        try:
            with httpdbg_initiator(
                records, method, *args, **kwargs
            ) as initiator_and_group:
                ret = await method(*args, **kwargs)
            return ret
        except Exception as ex:
            callargs = getcallargs(method, *args, **kwargs)

            if "str_or_url" in callargs:
                if initiator_and_group:
                    initiator, group, is_new = initiator_and_group
                    if is_new:
                        records.add_new_record_exception(
                            initiator, group, str(callargs["str_or_url"]), ex
                        )
            raise

    return hook


@contextmanager
def hook_aiohttp(records: HTTPRecords) ->Generator[None, None, None]:
    """TODO: Implement this function"""
    import aiohttp
    
    from aiohttp import ClientSession
    
    # Get the request method - try _request first (newer aiohttp), then request (older)
    method = getattr(ClientSession, "_request", None) or getattr(ClientSession, "request", None)
    
    # Create the hooked version
    hooked_method = set_hook_for_aiohttp_async(records, method)
    
    # Decorate the method
    decorate(ClientSession, method.__name__, hooked_method)
    
    try:
        yield
    finally:
        # Undecorate to restore original method
        undecorate(ClientSession, method.__name__)
