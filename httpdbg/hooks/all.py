from contextlib import contextmanager
from typing import Generator
from typing import Union

from httpdbg.hooks.aiohttp import hook_aiohttp
from httpdbg.hooks.external import watcher_external
from httpdbg.hooks.fastapi import hook_fastapi
from httpdbg.hooks.flask import hook_flask
from httpdbg.hooks.generic import hook_generic
from httpdbg.hooks.h2 import hook_h2
from httpdbg.hooks.http import hook_http
from httpdbg.hooks.httpx import hook_httpx
from httpdbg.hooks.pytest import hook_pytest
from httpdbg.hooks.requests import hook_requests
from httpdbg.hooks.socket import hook_socket
from httpdbg.hooks.starlette import hook_starlette
from httpdbg.hooks.unittest import hook_unittest
from httpdbg.hooks.urllib3 import hook_urllib3
from httpdbg.hooks.uvicorn import hook_uvicorn

from httpdbg.records import HTTPRecords


@contextmanager
@contextmanager
def httprecord(records: HTTPRecords=None, initiators: Union[list[str], None]=None, client: bool=True, server: bool=False, ignore: tuple[tuple[str, int], ...]=(), multiprocess: bool=True) -> Generator[HTTPRecords, None, None]:
    """TODO: Implement this function"""
    if records is None:
        records = HTTPRecords()

    enabled_hooks = []

    try:
        if client:
            for hook in [hook_requests, hook_httpx, hook_urllib3, hook_aiohttp, hook_socket, hook_h2, hook_generic]:
                try:
                    hook.init(records=records, initiators=initiators, ignore=ignore, multiprocess=multiprocess)
                    enabled_hooks.append(hook)
                except Exception:
                    pass

        if server:
            for hook in [hook_flask, hook_fastapi, hook_starlette, hook_uvicorn, hook_pytest, hook_unittest, hook_external]:
                try:
                    hook.init(records=records, initiators=initiators, ignore=ignore, multiprocess=multiprocess)
                    enabled_hooks.append(hook)
                except Exception:
                    pass

        yield records

    finally:
        for hook in enabled_hooks:
            hook.term()
