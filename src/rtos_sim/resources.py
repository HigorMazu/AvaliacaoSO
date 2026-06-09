from __future__ import annotations

from collections import deque
from dataclasses import dataclass
import threading
import time


class SharedLog:
    def __init__(self) -> None:
        self._records: list[str] = []
        self._lock = threading.Lock()

    def write(self, message: str) -> None:
        with self._lock:
            self._records.append(message)

    def records(self) -> list[str]:
        with self._lock:
            return list(self._records)

    def tail(self, limit: int = 20) -> list[str]:
        with self._lock:
            return self._records[-limit:]


class SharedCounter:
    def __init__(self) -> None:
        self.value = 0
        self._lock = threading.Lock()

    def increment_unsafe(self, repetitions: int) -> None:
        for _ in range(repetitions):
            current = self.value
            time.sleep(0.00001)
            self.value = current + 1

    def increment_safe(self, repetitions: int) -> None:
        for _ in range(repetitions):
            with self._lock:
                current = self.value
                time.sleep(0.00001)
                self.value = current + 1


class BoundedBuffer:
    def __init__(self, capacity: int, log: SharedLog) -> None:
        if capacity <= 0:
            raise ValueError("capacity must be greater than zero")
        self._items: deque[str] = deque()
        self._mutex = threading.Lock()
        self._empty = threading.Semaphore(capacity)
        self._full = threading.Semaphore(0)
        self._log = log

    def produce(self, producer: str, item: str) -> None:
        self._empty.acquire()
        with self._mutex:
            self._items.append(item)
            self._log.write(f"{producer} produced {item}; buffer={list(self._items)}")
        self._full.release()

    def consume(self, consumer: str) -> str:
        self._full.acquire()
        with self._mutex:
            item = self._items.popleft()
            self._log.write(f"{consumer} consumed {item}; buffer={list(self._items)}")
        self._empty.release()
        return item


@dataclass
class LockAttempt:
    worker: str
    resource: str
    acquired: bool
    detail: str


class ResourceManager:
    def __init__(self, resource_names: list[str], log: SharedLog) -> None:
        self._locks = {name: threading.Lock() for name in resource_names}
        self._log = log

    def acquire_in_order(
        self,
        worker: str,
        resources: list[str],
        timeout: float = 0.2,
    ) -> bool:
        acquired: list[str] = []
        for resource in sorted(resources):
            ok = self._locks[resource].acquire(timeout=timeout)
            if not ok:
                self._log.write(f"{worker} failed to acquire {resource}; releasing {acquired}")
                for owned in reversed(acquired):
                    self._locks[owned].release()
                return False
            acquired.append(resource)
            self._log.write(f"{worker} acquired {resource}")

        time.sleep(0.02)
        for owned in reversed(acquired):
            self._locks[owned].release()
            self._log.write(f"{worker} released {owned}")
        return True

    def unsafe_two_resource_task(
        self,
        worker: str,
        first: str,
        second: str,
        attempts: list[LockAttempt],
        barrier: threading.Barrier,
    ) -> None:
        self._locks[first].acquire()
        attempts.append(LockAttempt(worker, first, True, "first resource locked"))
        barrier.wait()
        time.sleep(0.05)
        ok = self._locks[second].acquire(timeout=0.15)
        attempts.append(
            LockAttempt(
                worker,
                second,
                ok,
                "timeout means a deadlock would happen without prevention",
            )
        )
        if ok:
            self._locks[second].release()
        self._locks[first].release()

