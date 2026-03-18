import argparse
from pathlib import Path
import sys
import time
from typing import Union

from httpdbg import __version__
from httpdbg.args import read_args
from httpdbg.export import export_html
from httpdbg.hooks.all import httprecord
from httpdbg.log import set_env_for_logging
from httpdbg.server import httpdbg_srv
from httpdbg.mode_console import run_console
from httpdbg.mode_module import run_module
from httpdbg.mode_script import run_script
from httpdbg.records import HTTPRecords


def print_msg(msg):
    sep = ".... - - .--. -.. -... --. .... - - .--. -.. -... --. .... - - .--. -.. -... --."
    msg = f"{sep}\n{msg}\n{sep}"
    print(msg)


def pyhttpdbg(params: argparse.Namespace, subparams: list[str], test_mode: bool=False):
    """TODO: Implement this function"""
    # Set up logging
    set_env_for_logging(params)
    
    # Start the HTTP debug server
    port = httpdbg_srv.start(params)
    
    # Initialize HTTP records to collect
    records = HTTPRecords()
    
    # Install hooks to capture HTTP requests/responses
    httprecord.init(records)
    
    try:
        # Run the target based on the mode
        if params.mode == "console":
            run_console(params, subparams)
        elif params.mode == "module":
            run_module(params, subparams)
        elif params.mode == "script":
            run_script(params, subparams)
    finally:
        # Stop the HTTP debug server
        httpdbg_srv.stop()
        
        # Export the recorded HTTP transactions to HTML
        export_html(records, params)
        
        # If not in test mode, display the output file path
        if not test_mode:
            print_msg(f"HTML output: {params.output_file}")


def pyhttpdbg_entry_point(test_mode=False):
    params, subparams = read_args(sys.argv[1:])
    if params.version:
        print(__version__)
    else:
        pyhttpdbg(params, subparams, test_mode=test_mode)


if __name__ == "__main__":
    pyhttpdbg_entry_point()
