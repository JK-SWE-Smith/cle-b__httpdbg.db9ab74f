from collections.abc import Callable
from contextlib import contextmanager
from typing import Generator


from httpdbg.hooks.utils import decorate
from httpdbg.hooks.utils import undecorate
from httpdbg.initiator import httpdbg_group
from httpdbg.records import HTTPRecords


def set_hook_for_http_server_handle_one_request(records: HTTPRecords, method: Callable):

    def hook(self, *args, **kwargs):
        from httpdbg.webapp.app import HttpbgHTTPRequestHandler

        if isinstance(self, HttpbgHTTPRequestHandler):
            # this request is for the httpdbg web server itself, we do not have to create a group
            ret = method(self, *args, **kwargs)
        else:
            # the group label/full_label will be updated when the endpoint method will be called
            with httpdbg_group(records, "one request", ""):
                ret = method(self, *args, **kwargs)

        return ret

    return hook


@contextmanager
def hook_http(records: HTTPRecords) ->Generator[None, None, None]:
    """Hook HTTP client and server methods to record HTTP activity"""
    import http.client
    import urllib.request
    
    from httpdbg.hooks.utils import decorate
    from httpdbg.hooks.utils import undecorate
    
    # Hook for http.client.HTTPConnection.request
    def hook_httpclient_request(self, method, url, body=None, headers={}):
        from httpdbg.webapp.app import HttpbgHTTPRequestHandler
        
        if isinstance(self, HttpbgHTTPRequestHandler):
            # this request is for the httpdbg web server itself
            return original_httpclient_request(self, method, url, body, headers)
        else:
            with httpdbg_group(records, method, url):
                return original_httpclient_request(self, method, url, body, headers)
    
    # Hook for http.client.HTTPConnection.getresponse
    def hook_httpclient_getresponse(self):
        return original_httpclient_getresponse(self)
    
    # Hook for urllib.request.urlopen
    def hook_urllib_request(url, data=None, timeout=None, *, cafile=None, capath=None, cadefault=False, context=None):
        from httpdbg.webapp.app import HttpbgHTTPRequestHandler
        
        # Get the full URL string
        url_str = url if isinstance(url, str) else str(url)
        
        with httpdbg_group(records, "GET" if data is None else "POST", url_str):
            return original_urllib_request(url, data, timeout, cafile=cafile, capath=capath, cadefault=cadefault, context=context)
    
    # Store original methods
    original_httpclient_request = http.client.HTTPConnection.request
    original_httpclient_getresponse = http.client.HTTPConnection.getresponse
    original_urllib_request = urllib.request.urlopen
    
    # Apply hooks
    decorate(http.client.HTTPConnection, "request", hook_httpclient_request)
    decorate(http.client.HTTPConnection, "getresponse", hook_httpclient_getresponse)
    decorate(urllib.request, "urlopen", hook_urllib_request)
    
    try:
        yield
    finally:
        # Remove hooks
        undecorate(http.client.HTTPConnection, "request")
        undecorate(http.client.HTTPConnection, "getresponse")
        undecorate(urllib.request, "urlopen")
