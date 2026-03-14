from __future__ import annotations

import platform
import threading
import time


class AlarmPlayer:
    def __init__(self, cooldown_seconds: float = 2.0) -> None:
        self.cooldown_seconds = cooldown_seconds
        self._last_trigger = 0.0
        self._lock = threading.Lock()

    def trigger(self) -> bool:
        with self._lock:
            now = time.time()
            if now - self._last_trigger < self.cooldown_seconds:
                return False
            self._last_trigger = now

        thread = threading.Thread(target=self._play_alarm, daemon=True)
        thread.start()
        return True

    def _play_alarm(self) -> None:
        system_name = platform.system().lower()
        if system_name == "windows":
            self._play_windows_alarm()
            return
        self._play_terminal_alarm()

    @staticmethod
    def _play_windows_alarm() -> None:
        try:
            import winsound

            for frequency, duration in ((1400, 250), (1800, 250), (2200, 400)):
                winsound.Beep(frequency, duration)
        except Exception:
            print("\a", end="", flush=True)

    @staticmethod
    def _play_terminal_alarm() -> None:
        for _ in range(3):
            print("\a", end="", flush=True)
            time.sleep(0.25)