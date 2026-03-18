from collections.abc import Callable
from contextlib import contextmanager
from typing import Generator

from httpdbg.hooks.utils import getcallargs
from httpdbg.hooks.utils import decorate
from httpdbg.hooks.utils import undecorate
from httpdbg.initiator import httpdbg_initiator
from httpdbg.records import HTTPRecords


def set_hook_for_requests(records: HTTPRecords, method: Callable):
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
def hook_requests(records: HTTPRecords) -> Generator[None, None, None]:
    hooks = False

    yield

    if hooks:
        requests.get = undecorate(requests.get)
        requests.post = undecorate(requests.post)
        requests.patch = undecorate(requests.patch)
        requests.put = undecorate(requests.put)
        requests.delete = undecorate(requests.delete)
        requests.head = undecorate(requests.head)
        requests.options = undecorate(requests.options)

        requests.request = undecorate(requests.request)

        requests.Session.get = undecorate(requests.Session.get)
        requests.Session.post = undecorate(requests.Session.post)
        requests.Session.patch = undecorate(requests.Session.patch)
        requests.Session.put = undecorate(requests.Session.put)
        requests.Session.delete = undecorate(requests.Session.delete)
        requests.Session.head = undecorate(requests.Session.head)
        requests.Session.options = undecorate(requests.Session.options)

        requests.Session.request = undecorate(requests.Session.request)
