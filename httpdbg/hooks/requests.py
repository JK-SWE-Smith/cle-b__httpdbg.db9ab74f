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
@contextmanager
def hook_requests(records: HTTPRecords) ->Generator[None, None, None]:
    """Hook all requests methods to record HTTP requests"""
    import requests
    
    # Methods to hook on the requests module
    methods = ["get", "post", "put", "delete", "patch", "head", "options"]
    
    # Store the original methods and their hooks
    original_methods = {}
    hooks = {}
    
    try:
        # Hook each method
        for method_name in methods:
            if hasattr(requests, method_name):
                method = getattr(requests, method_name)
                original_methods[method_name] = method
                hooks[method_name] = set_hook_for_requests(records, method)
                decorate(method, hooks[method_name])
        
        # Also hook Session.request for session-based requests
        if hasattr(requests, "Session"):
            session_cls = requests.Session
            original_methods["Session"] = session_cls
            if hasattr(session_cls, "request"):
                original_session_request = session_cls.request
                hooks["Session"] = set_hook_for_requests(records, original_session_request)
                decorate(original_session_request, hooks["Session"])
        
        yield
    finally:
        # Undecorate all hooked methods
        for method_name, original_method in original_methods.items():
            if method_name in hooks:
                undecorate(original_method, hooks[method_name])
