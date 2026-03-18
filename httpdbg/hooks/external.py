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
def watcher_external(
    records: HTTPRecords,
    initiators: Union[list[str], None] = None,
    server: bool = False,
) -> Generator[HTTPRecords, None, None]:
    if HTTPDBG_MULTIPROCESS_DIR not in os.environ:
        with tempfile.TemporaryDirectory(prefix="httpdbg_") as httpdbg_multiprocess_dir:

            logger().info(f"watcher_external {httpdbg_multiprocess_dir}")
            os.environ[HTTPDBG_MULTIPROCESS_DIR] = httpdbg_multiprocess_dir

            # we use a custom sitecustomize.py script to record the request in the subprocesses.
            # It doesn't work if the subprocess is created using the "fork" method
            # instead of the "spawn" method.
            template = os.path.join(
                os.path.dirname(os.path.abspath(__file__)),
                "template_sitecustomize.py",
            )
            sitecustomize = os.path.join(httpdbg_multiprocess_dir, "sitecustomize.py")

            with open(template) as f:
                template_content = f.read()

            if initiators:
                template_content = template_content.replace(
                    "HTTPDBG_INITIATORS = []", f"HTTPDBG_INITIATORS = {initiators}", 1
                )

            template_content = template_content.replace(
                "HTTPDBG_RECORD_SERVER = False", f"HTTPDBG_RECORD_SERVER = {server}", 1
            )

            with open(sitecustomize, "w") as f:
                f.write(template_content)

            if "PYTHONPATH" in os.environ:
                os.environ["PYTHONPATH"] = (
                    f"{httpdbg_multiprocess_dir}:{os.environ['PYTHONPATH']}"
                )
            else:
                os.environ["PYTHONPATH"] = httpdbg_multiprocess_dir

            try:
                watcher = WatcherSubprocessDirThread(
                    records, httpdbg_multiprocess_dir, 1.0
                )
                watcher.start()

                yield records
            finally:
                watcher.shutdown()
    else:
        yield records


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
