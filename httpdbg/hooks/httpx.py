from collections.abc import Callable
from contextlib import contextmanager
from typing import Generator

from httpdbg.hooks.utils import getcallargs
from httpdbg.hooks.utils import decorate
from httpdbg.hooks.utils import undecorate
from httpdbg.initiator import httpdbg_initiator
from httpdbg.records import HTTPRecords


def set_hook_for_httpx_async(records: HTTPRecords, method: Callable):
    """TODO: Implement this function"""
    async def hook(*args, **kwargs):
        initiator_and_group = None
        try:
            async with httpdbg_initiator(
                records, method, *args, **kwargs
            ) as initiator_and_group:
                ret = await method(*args, **kwargs)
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


def set_hook_for_httpx(records: HTTPRecords, method: Callable):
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
@contextmanager
def hook_httpx(records: HTTPRecords) -> Generator[None, None, None]:
    """Hook httpx to record HTTP requests"""
    import httpx

    # Hook sync httpx.Client.request
    decorate(
        httpx.Client,
        "request",
        set_hook_for_httpx(records, httpx.Client.request),
    )

    # Hook async httpx.AsyncClient.request
    decorate(
        httpx.AsyncClient,
        "request",
        set_hook_for_httpx_async(records, httpx.AsyncClient.request),
    )

    try:
        yield
    finally:
        # Restore original methods
        undecorate(httpx.Client, "request")
        undecorate(httpx.AsyncClient, "request")
