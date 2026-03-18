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
        """TODO: Implement this function"""
        self._multiprocess_dir = os.environ[HTTPDBG_MULTIPROCESS_DIR]
        self._records = HTTPRecords()
        self._stop_event = threading.Event()
        self._save_thread = None

    def _save_to_disk_loop(self):
        """TODO: Implement this function"""
        while not self._stop_event.is_set():
            self.save_to_disk()
            self._stop_event.wait(1)  # Save every 1 second

    def save_to_disk(self):
        """TODO: Implement this function"""
        if not self._records:
            return

        # Create a unique filename based on process ID
        filename = f"httpdbg_{os.getpid()}.pkl"
        filepath = os.path.join(self._multiprocess_dir, filename)

        try:
            with open(filepath, 'wb') as f:
                pickle.dump(self._records, f)
        except Exception as e:
            logger.error(f"Failed to save HTTP records to disk: {e}")

    def start(self):
        """Start recording."""
        """TODO: Implement this function"""
        # Enable HTTP recording hooks
        httprecord.enable(self._records)

        # Start the background thread for periodic saves
        self._save_thread = threading.Thread(target=self._save_to_disk_loop, daemon=True)
        self._save_thread.start()

    def stop(self):
        """Stop recording."""
        """TODO: Implement this function"""
        # Disable HTTP recording hooks
        httprecord.disable()

        # Signal the background thread to stop
        self._stop_event.set()

        # Wait for the background thread to finish
        if self._save_thread is not None:
            self._save_thread.join(timeout=5)

        # Final save to ensure all records are persisted
        self.save_to_disk()


if HTTPDBG_MULTIPROCESS_DIR in os.environ:

    if not hasattr(sys, "_httpdbg_enabled"):
        sys._httpdbg_enabled = True  # type: ignore[attr-defined]

        # start recording when the process starts and stop it when process exists
        httprecorder = HttpdbgRecorder()
        httprecorder.start()

        atexit.register(httprecorder.stop)
