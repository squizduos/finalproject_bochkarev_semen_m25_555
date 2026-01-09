import logging
import threading
import time

from valutatrade_hub.parser_service.updater import RatesUpdater

logger = logging.getLogger(__name__)


class RatesScheduler:
    def __init__(self, updater: RatesUpdater, interval_seconds: int = 300):
        self.updater = updater
        self.interval_seconds = interval_seconds
        self._running = False
        self._thread = None
        self._lock = threading.Lock()

    def start(self):
        with self._lock:
            if self._running:
                logger.warning("Scheduler is already running")
                return

            self._running = True
            self._thread = threading.Thread(target=self._run, daemon=True)
            self._thread.start()
            logger.info(f"Scheduler started with interval {self.interval_seconds} seconds")

    def stop(self):
        with self._lock:
            if not self._running:
                return

            self._running = False
            if self._thread:
                self._thread.join(timeout=5)
            logger.info("Scheduler stopped")

    def _run(self):
        while self._running:
            try:
                self.updater.run_update()
            except Exception as e:
                logger.error(f"Error in scheduled update: {e}")

            for _ in range(self.interval_seconds):
                if not self._running:
                    break
                time.sleep(1)

    def is_running(self) -> bool:
        with self._lock:
            return self._running

