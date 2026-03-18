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

    def __init__(self, records: HTTPRecords, directory: str, delay: float
        ) -> None:
        """Initialize the watcher thread.
        
        Args:
            records: The HTTPRecords object to merge loaded records into.
            directory: The directory to watch for pickle files.
            delay: The delay in seconds between each check for new dumps.
        """
        super().__init__(daemon=True)
        self.records = records
        self.directory = directory
        self.delay = delay
        self._stop_event = threading.Event()

    def load_dump(self):
        """Load pickle files from the directory and merge them into records."""
        # Find all pickle files in the directory
        pickle_files = glob.glob(os.path.join(self.directory, "*.pkl"))
        
        for pickle_file in pickle_files:
            try:
                with open(pickle_file, "rb") as f:
                    loaded_records = pickle.load(f)
                    # Merge the loaded records into the main records object
                    self.records.extend(loaded_records)
                # Remove the pickle file after loading to avoid processing it again
                os.remove(pickle_file)
            except Exception:
                # If there's an error reading the file, just skip it
                # (it might be in the process of being written)
                pass

    def run(self):
        """Main loop that periodically checks for new dumps."""
        while not self._stop_event.is_set():
            self.load_dump()
            # Wait for the delay or until shutdown is requested
            self._stop_event.wait(self.delay)

    def shutdown(self):
        """Stop the watcher thread."""
        self._stop_event.set()
