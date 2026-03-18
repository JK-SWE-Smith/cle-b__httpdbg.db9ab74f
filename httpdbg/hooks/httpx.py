from collections.abc import Callable
from contextlib import contextmanager
from typing import Generator

from httpdbg.hooks.utils import getcallargs
from httpdbg.hooks.utils import decorate
from httpdbg.hooks.utils import undecorate
from httpdbg.initiator import httpdbg_initiator
from httpdbg.records import HTTPRecords


def set_hook_for_httpx_async(records: HTTPRecords, method: Callable):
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
def hook_httpx(records: HTTPRecords) -> Generator[None, None, None]:
    hooks = False

    yield

    if hooks:
        httpx.AsyncClient.get = undecorate(httpx.AsyncClient.get)
        httpx.AsyncClient.post = undecorate(httpx.AsyncClient.post)
        httpx.AsyncClient.patch = undecorate(httpx.AsyncClient.patch)
        httpx.AsyncClient.put = undecorate(httpx.AsyncClient.put)
        httpx.AsyncClient.delete = undecorate(httpx.AsyncClient.delete)
        httpx.AsyncClient.head = undecorate(httpx.AsyncClient.head)
        httpx.AsyncClient.options = undecorate(httpx.AsyncClient.options)
        httpx.AsyncClient.request = undecorate(httpx.AsyncClient.request)

        httpx.Client.get = undecorate(httpx.Client.get)
        httpx.Client.post = undecorate(httpx.Client.post)
        httpx.Client.patch = undecorate(httpx.Client.patch)
        httpx.Client.put = undecorate(httpx.Client.put)
        httpx.Client.delete = undecorate(httpx.Client.delete)
        httpx.Client.head = undecorate(httpx.Client.head)
        httpx.Client.options = undecorate(httpx.Client.options)
        httpx.Client.request = undecorate(httpx.Client.request)

        httpx.get = undecorate(httpx.get)
        httpx.post = undecorate(httpx.post)
        httpx.patch = undecorate(httpx.patch)
        httpx.put = undecorate(httpx.put)
        httpx.delete = undecorate(httpx.delete)
        httpx.head = undecorate(httpx.head)
        httpx.options = undecorate(httpx.options)
        httpx.request = undecorate(httpx.request)
