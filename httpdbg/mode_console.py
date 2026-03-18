# -*- coding: utf-8 -*-
import code
from typing import Union

from httpdbg.records import HTTPRecords
from httpdbg.initiator import httpdbg_group


def console_exit():
    raise SystemExit


class InteractiveConsoleWithHistory(code.InteractiveConsole):

    def __init__(self, records: HTTPRecords, locals=None):
        """Interactive console with history support for httpdbg."""
        super().__init__(locals)
        self.records = records

    def push(self, line):
        """Push a line of code to the interpreter."""
        return super().push(line)


def run_console(
    records: HTTPRecords, test_mode: bool = False
) -> Union[InteractiveConsoleWithHistory, None]:
    try:
        vars = globals()
        vars.update(locals())

        try:
            # adds history and autocompletion capabilities
            import readline
            import rlcompleter

            readline.set_completer(rlcompleter.Completer(vars).complete)
            readline.parse_and_bind("tab: complete")
        except ImportError:  # pragma: no cover
            # readline is not available on Windows
            pass

        vars.update({"exit": console_exit})

        new_console = InteractiveConsoleWithHistory(records, vars)
        if not test_mode:
            new_console.interact()  # pragma: no cover
        else:
            new_console.push("print('test_mode is on')")
            return new_console
    except SystemExit:  # pragma: no cover
        pass

    return None
