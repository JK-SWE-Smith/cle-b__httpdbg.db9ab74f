# -*- coding: utf-8 -*-
from contextlib import contextmanager
from typing import Generator
import glob
import os
import pickle
import tempfile
import time
import threading
from typing import Union

from httpdbg.env import HTTPDBG_MULTIPROCESS_DIR
from httpdbg.log import logger
from httpdbg.records import HTTPRecords


@contextmanager
@contextmanager
def watcher_external(records: HTTPRecords, initiators: Union[list[str],
    None]=None, server: bool=False) ->Generator[HTTPRecords, None, None]:
    """TODO: Implement this function"""
    # Create a temporary directory for storing records from subprocesses
    directory = tempfile.mkdtemp(prefix="httpdbg_")
    
    # Set the environment variable to tell subprocesses where to dump their records
    os.environ[HTTPDBG_MULTIPROCESS_DIR] = directory
    
    # Create and start the watcher thread
    watcher_thread = WatcherSubprocessDirThread(records, directory, delay=0.1)
    watcher_thread.start()
    
    try:
        yield records
    finally:
        # Clean up: stop the watcher thread
        watcher_thread.shutdown()
        
        # Remove the environment variable
        os.environ.pop(HTTPDBG_MULTIPROCESS_DIR, None)
        
        # Clean up the temporary directory
        try:
            os.rmdir(directory)
        except OSError:
            # Directory might not be empty or already removed
            pass


class WatcherSubprocessDirThread(threading.Thread):
    def __init__(self, records: HTTPRecords, directory: str, delay: float) -> None:
        self.records: HTTPRecords = records
        self.directory: str = directory
        self.delay: float = delay
        self._running: bool = True
        threading.Thread.__init__(self)

    def load_dump(self):
        for dump in glob.glob(os.path.join(self.directory, "*.httpdbgrecords")):
            with open(dump, "rb") as dumpfile:
                newrecords: HTTPRecords = pickle.load(dumpfile)
                self.records.requests.update(newrecords.requests)
                self.records.initiators.update(newrecords.initiators)
                self.records.groups.update(newrecords.groups)

    def run(self):
        while self._running:
            self.load_dump()
            time.sleep(self.delay)

    def shutdown(self):
        self._running = False
        self.join(timeout=5)
        self.load_dump()
