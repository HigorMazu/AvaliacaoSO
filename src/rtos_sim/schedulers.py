from __future__ import annotations

from collections import deque
from enum import Enum

from .models import RTProcess


class SchedulerName(Enum):
    FIFO = "fifo"
    ROUND_ROBIN = "rr"
    PRIORITY = "priority"
    EDF = "edf"
    SJF = "sjf"


class Scheduler:
    label = "Base"

    def choose(self, ready: list[RTProcess], current_tick: int) -> RTProcess | None:
        raise NotImplementedError

    def after_execution(self, process: RTProcess, finished: bool) -> None:
        return None


class FIFOScheduler(Scheduler):
    label = "FIFO"

    def choose(self, ready: list[RTProcess], current_tick: int) -> RTProcess | None:
        if not ready:
            return None
        return min(ready, key=lambda process: (process.created_at, process.pid))


class RoundRobinScheduler(Scheduler):
    label = "Round Robin"

    def __init__(self) -> None:
        self._queue: deque[int] = deque()

    def choose(self, ready: list[RTProcess], current_tick: int) -> RTProcess | None:
        if not ready:
            self._queue.clear()
            return None

        ready_by_pid = {process.pid: process for process in ready}
        self._queue = deque(pid for pid in self._queue if pid in ready_by_pid)

        for process in sorted(ready, key=lambda item: (item.created_at, item.pid)):
            if process.pid not in self._queue:
                self._queue.append(process.pid)

        pid = self._queue.popleft()
        return ready_by_pid[pid]

    def after_execution(self, process: RTProcess, finished: bool) -> None:
        if not finished:
            self._queue.append(process.pid)


class PriorityScheduler(Scheduler):
    label = "Prioridade"

    def choose(self, ready: list[RTProcess], current_tick: int) -> RTProcess | None:
        if not ready:
            return None
        return min(ready, key=lambda process: (process.priority, process.created_at, process.pid))


class EDFScheduler(Scheduler):
    label = "EDF"

    def choose(self, ready: list[RTProcess], current_tick: int) -> RTProcess | None:
        if not ready:
            return None
        return min(ready, key=lambda process: (process.deadline, process.created_at, process.pid))


class SJFScheduler(Scheduler):
    label = "SJF"

    def choose(self, ready: list[RTProcess], current_tick: int) -> RTProcess | None:
        if not ready:
            return None
        return min(ready, key=lambda process: (process.remaining_time, process.created_at, process.pid))


def make_scheduler(name: str) -> Scheduler:
    normalized = name.strip().lower()
    if normalized in {"fifo", "1"}:
        return FIFOScheduler()
    if normalized in {"rr", "round_robin", "round robin", "2"}:
        return RoundRobinScheduler()
    if normalized in {"priority", "prioridade", "3"}:
        return PriorityScheduler()
    if normalized in {"edf", "4"}:
        return EDFScheduler()
    if normalized in {"sjf", "5"}:
        return SJFScheduler()
    raise ValueError(f"Escalonador desconhecido: {name}")


def scheduler_options() -> str:
    return "1-FIFO, 2-Round Robin, 3-Prioridade, 4-EDF, 5-SJF"
