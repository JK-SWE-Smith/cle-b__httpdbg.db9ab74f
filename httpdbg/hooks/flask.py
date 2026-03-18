# -*- coding: utf-8 -*-
from collections.abc import Callable
from contextlib import contextmanager
import functools
from functools import wraps
from typing import Generator


from httpdbg.hooks.utils import getcallargs
from httpdbg.hooks.utils import decorate
from httpdbg.hooks.utils import undecorate
from httpdbg.initiator import httpdbg_endpoint
from httpdbg.records import HTTPRecords


def set_hook_flask_endpoint(records: HTTPRecords, method: Callable):

    @wraps(
        method
    )  # to avoid AssertionError: View function mapping is overwriting an existing endpoint function: hook
    def hook(*args, **kwargs):

        with httpdbg_endpoint(
            records,
            method,
            *args,
            **kwargs,
        ):
            ret = method(*args, **kwargs)
        return ret

    return hook


def set_hook_flask_add_url_rule(
    records: HTTPRecords,
    method: Callable,
    already_mapped: dict[Callable, Callable],
):

    def hook(*args, **kwargs):

        callargs = getcallargs(method, *args, **kwargs)

        param = "view_func"

        if param in callargs:
            original_view_func = callargs[param]
            if original_view_func not in already_mapped:
                callargs[param] = decorate(
                    records, callargs[param], set_hook_flask_endpoint
                )
                already_mapped[original_view_func] = callargs[param]
            else:
                callargs[param] = already_mapped[original_view_func]

            args = tuple(
                callargs[param] if x == original_view_func else x for x in args
            )
            if param in kwargs:
                kwargs[param] = callargs[param]

        return method(*args, **kwargs)

    return hook


def set_hook_flask_register_error_handler(
    records: HTTPRecords,
    method: Callable,
    already_mapped: dict[Callable, Callable],
):

    def hook(*args, **kwargs):

        callargs = getcallargs(method, *args, **kwargs)

        param = "f"

        if param in callargs:
            original_view_func = callargs[param]
            if original_view_func not in already_mapped:
                callargs[param] = decorate(
                    records, callargs[param], set_hook_flask_endpoint
                )
                already_mapped[original_view_func] = callargs[param]
            else:
                callargs[param] = already_mapped[original_view_func]

            args = tuple(
                callargs[param] if x == original_view_func else x for x in args
            )
            if param in kwargs:
                kwargs[param] = callargs[param]

        return method(*args, **kwargs)

    return hook


@contextmanager
def hook_flask(records: HTTPRecords) ->Generator[None, None, None]:
    """Hook into Flask to trace HTTP requests"""
    import flask
    
    # Dictionary to keep track of already mapped view functions
    already_mapped = {}
    
    # Get the Flask app from the current context or use the flask module directly
    # We need to hook into the Flask app's methods
    app = flask.current_app._get_current_object() if flask.current_app else None
    
    # Create hooks for Flask's add_url_rule and register_error_handler
    hook_add_url_rule = set_hook_flask_add_url_rule(
        records, app.add_url_rule if app else flask.Flask.add_url_rule, already_mapped
    )
    hook_register_error_handler = set_hook_flask_register_error_handler(
        records, app.register_error_handler if app else flask.Flask.register_error_handler, already_mapped
    )
    
    # Apply the hooks
    if app:
        decorate(app, "add_url_rule", hook_add_url_rule)
        decorate(app, "register_error_handler", hook_register_error_handler)
    else:
        decorate(flask.Flask, "add_url_rule", hook_add_url_rule)
        decorate(flask.Flask, "register_error_handler", hook_register_error_handler)
    
    try:
        yield
    finally:
        # Remove the hooks
        if app:
            undecorate(app, "add_url_rule")
            undecorate(app, "register_error_handler")
        else:
            undecorate(flask.Flask, "add_url_rule")
            undecorate(flask.Flask, "register_error_handler")
