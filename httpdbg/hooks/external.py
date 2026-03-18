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

            with open(template) as f:
                pass

            if initiators:
                pass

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
                newrecords.requests.update(self.records.requests)
                newrecords.initiators.update(self.records.initiators)
                newrecords.groups.update(self.records.groups)

    def run(self):
        while self._running:
            self.load_dump()
            time.sleep(self.delay)

    def shutdown(self):
        self._running = False
        self.join(timeout=5)
        self.load_dump()
