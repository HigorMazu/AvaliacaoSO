from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from enum import Enum
import threading


class ReplacementAlgorithm(Enum):
    FIFO = "fifo"
    LRU = "lru"


@dataclass
class PageFrame:
    key: str
    pid: int
    page: int
    loaded_at: int
    last_used_at: int


@dataclass
class MemoryEvent:
    tick: int
    pid: int
    page: int
    hit: bool
    victim: str | None
    frames: list[str]


class MemoryManager:
    def __init__(
        self,
        frame_count: int = 4,
        algorithm: ReplacementAlgorithm = ReplacementAlgorithm.LRU,
    ) -> None:
        if frame_count <= 0:
            raise ValueError("quantidade de quadros deve ser maior que zero")
        self.frame_count = frame_count
        self.algorithm = algorithm
        self._frames: dict[str, PageFrame] = {}
        self._fifo_order: deque[str] = deque()
        self._lock = threading.RLock()
        self.hits = 0
        self.faults = 0
        self.events: list[MemoryEvent] = []

    def request_page(self, pid: int, page: int, tick: int) -> MemoryEvent:
        key = self._key(pid, page)
        with self._lock:
            victim: str | None = None
            if key in self._frames:
                self.hits += 1
                self._frames[key].last_used_at = tick
                event = MemoryEvent(tick, pid, page, True, None, self.frame_names())
                self.events.append(event)
                return event

            self.faults += 1
            if len(self._frames) >= self.frame_count:
                victim = self._choose_victim()
                self._frames.pop(victim, None)

            self._frames[key] = PageFrame(
                key=key,
                pid=pid,
                page=page,
                loaded_at=tick,
                last_used_at=tick,
            )
            self._fifo_order.append(key)
            event = MemoryEvent(tick, pid, page, False, victim, self.frame_names())
            self.events.append(event)
            return event

    def frame_names(self) -> list[str]:
        return sorted(self._frames.keys())

    def stats(self) -> dict[str, float | int | str]:
        total = self.hits + self.faults
        hit_rate = self.hits / total if total else 0.0
        return {
            "algorithm": self.algorithm.value.upper(),
            "frames": self.frame_count,
            "hits": self.hits,
            "faults": self.faults,
            "hit_rate": round(hit_rate, 2),
        }

    def _choose_victim(self) -> str:
        if self.algorithm == ReplacementAlgorithm.FIFO:
            while self._fifo_order:
                candidate = self._fifo_order.popleft()
                if candidate in self._frames:
                    return candidate
        return min(self._frames.values(), key=lambda frame: frame.last_used_at).key

    @staticmethod
    def _key(pid: int, page: int) -> str:
        return f"P{pid}:{page}"
