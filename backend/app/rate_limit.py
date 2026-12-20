"""Bounded process-local limits for the single-worker prototype."""
from collections import deque
from math import ceil
from threading import Lock
from time import monotonic

from fastapi import HTTPException


class SlidingWindow:
    def __init__(self, limit=120, seconds=60, capacity=10000, clock=monotonic):
        self.limit = limit
        self.seconds = seconds
        self.capacity = capacity
        self.clock = clock
        self.entries = {}
        self.lock = Lock()

    def check(self, key):
        now = self.clock()
        with self.lock:
            expired = [item for item, times in self.entries.items()
                       if times[-1] <= now - self.seconds]
            for item in expired:
                del self.entries[item]
            if key not in self.entries and len(self.entries) >= self.capacity:
                raise HTTPException(429, detail="RATE_LIMITED", headers={"Retry-After": str(self.seconds)})
            times = self.entries.setdefault(key, deque())
            while times and times[0] <= now - self.seconds:
                times.popleft()
            if len(times) >= self.limit:
                retry = max(1, ceil(times[0] + self.seconds - now))
                raise HTTPException(429, detail="RATE_LIMITED", headers={"Retry-After": str(retry)})
            times.append(now)


user_requests = SlidingWindow()
ip_requests = SlidingWindow(limit=600)
