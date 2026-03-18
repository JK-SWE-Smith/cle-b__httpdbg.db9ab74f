# -*- coding: utf-8 -*-
import os
import runpy
import sys
import traceback

from httpdbg.log import logger


def run_script(argv: list[str]) -> None:
    """TODO: Implement this function"""
    if not argv:
        return
    
    script_path = argv[0]
    script_args = argv[1:]
    
    # Save the original sys.argv
    old_argv = sys.argv
    
    # Set sys.argv to the script arguments
    sys.argv = [script_path] + script_args
    
    try:
        # Run the script
        runpy.run_path(script_path, run_name='__main__')
    except SystemExit:
        # Allow SystemExit to propagate (e.g., from sys.exit())
        pass
    except Exception:
        # Log any other exceptions that occur
        logger.error(traceback.format_exc())
    finally:
        # Restore the original sys.argv
        sys.argv = old_argv
