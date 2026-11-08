from collections import defaultdict, deque
from threading import Lock
from time import monotonic


class QuoteRateLimiter:
    """Small per-process limiter; the reverse proxy remains the production boundary."""

    def __init__(self) -> None:
        self._attempts: dict[str, deque[float]] = defaultdict(deque)
        self._lock = Lock()

    def allow(self, client_key: str, limit: int, window_seconds: int) -> bool:
        now = monotonic()
        cutoff = now - window_seconds
        with self._lock:
            attempts = self._attempts[client_key]
            while attempts and attempts[0] < cutoff:
                attempts.popleft()
            if len(attempts) >= limit:
                return False
            attempts.append(now)
            if len(self._attempts) > 10_000:
                self._attempts = defaultdict(
                    deque,
                    {
                        key: values
                        for key, values in self._attempts.items()
                        if values and values[-1] >= cutoff
                    },
                )
            return True

    def clear(self) -> None:
        with self._lock:
            self._attempts.clear()
