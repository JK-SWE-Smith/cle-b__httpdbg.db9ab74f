# -*- coding: utf-8 -*-
from collections.abc import Callable
from contextlib import contextmanager
from functools import wraps
from typing import Generator

from httpdbg.hooks.utils import decorate
from httpdbg.hooks.utils import getcallargs
from httpdbg.hooks.utils import undecorate
from httpdbg.records import HTTPRecords


def set_hook_starlette_request_init(records: HTTPRecords, method: Callable):

    @wraps(method)
    def hook(self, *args, **kwargs):
        """TODO: Implement this function"""
        # Call the original __init__ method
        self.__wrapped__(*args, **kwargs)
    
        # Record the request information
        records.add_init_request(
            self,
            method=self.method,
            url=str(self.url),
            headers=dict(self.headers),
        )

    return hook


@contextmanager
def hook_starlette(records: HTTPRecords) -> Generator[None, None, None]:
    hooks = False
    try:
        import starlette.requests

        starlette.requests.Request.__init__ = decorate(
            records,
            starlette.requests.Request.__init__,
            set_hook_starlette_request_init,
        )

        hooks = True
    except ImportError:
        pass

    yield

    if hooks:
        starlette.requests.Request.__init__ = undecorate(
            starlette.requests.Request.__init__
        )
