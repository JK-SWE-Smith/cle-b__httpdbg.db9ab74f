import atexit
import os
import pickle
import sys
import time
import threading
from typing import Union
import uuid

from httpdbg import HTTPRecords
from httpdbg.env import HTTPDBG_MULTIPROCESS_DIR
from httpdbg.hooks.all import httprecord
from httpdbg.log import logger

HTTPDBG_INITIATORS = []  # type: ignore
HTTPDBG_RECORD_SERVER = False


class HttpdbgRecorder:
    """Records the HTTP requests in subprocesses and saves them to disk."""

    def __init__(self):
        self._running: bool = False
        self.fname: str = os.path.join(
            os.environ[HTTPDBG_MULTIPROCESS_DIR], str(uuid.uuid1())
        )
        self.context = None
        self.records: Union[HTTPRecords, None] = None

    def save_to_disk(self):
        if self.records and len(self.records.requests) > 0:
            with open(f"{self.fname}.httpdbgrecords.tmp", "wb") as f:
                pickle.dump(self.records, f)
            os.replace(
                f"{self.fname}.httpdbgrecords", f"{self.fname}.httpdbgrecords.tmp"
            )

    def start(self):
        """Start recording."""
        self.context = httprecord(
            initiators=HTTPDBG_INITIATORS, server=HTTPDBG_RECORD_SERVER
        )
        self.records = self.context.__enter__()
        self._running = True
        self._thread = threading.Thread(target=self._save_to_disk_loop, daemon=True)
        self._thread.start()


if HTTPDBG_MULTIPROCESS_DIR in os.environ:

    if not hasattr(sys, "_httpdbg_enabled"):
        sys._httpdbg_enabled = True  # type: ignore[attr-defined]

        # start recording when the process starts and stop it when process exists
        httprecorder = HttpdbgRecorder()
        httprecorder.start()

        atexit.register(httprecorder.stop)
