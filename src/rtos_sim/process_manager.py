from __future__ import annotations

import itertools
import threading

from .models import ProcessState, RTProcess


class ProcessManager:
    def __init__(self) -> None:
        self._next_pid = itertools.count(1)
        self._processes: dict[int, RTProcess] = {}
        self._lock = threading.RLock()

    @property
    def lock(self) -> threading.RLock:
        return self._lock

    def create_process(
        self,
        name: str,
        priority: int,
        total_time: int,
        deadline: int,
        quantum: int = 1,
        created_at: int = 0,
        page_sequence: list[int] | None = None,
    ) -> RTProcess:
        with self._lock:
            pid = next(self._next_pid)
            process = RTProcess(
                pid=pid,
                name=name,
                priority=priority,
                total_time=total_time,
                deadline=deadline,
                quantum=quantum,
                created_at=created_at,
                page_sequence=page_sequence or [],
            )
            process.mark_ready()
            self._processes[pid] = process
            return process

    def list_processes(self) -> list[RTProcess]:
        with self._lock:
            return sorted(self._processes.values(), key=lambda process: process.pid)

    def get(self, pid: int) -> RTProcess | None:
        with self._lock:
            return self._processes.get(pid)

    def ready_processes(self) -> list[RTProcess]:
        with self._lock:
            return [
                process
                for process in self._processes.values()
                if process.state == ProcessState.READY
            ]

    def unfinished_processes(self) -> list[RTProcess]:
        with self._lock:
            return [
                process
                for process in self._processes.values()
                if process.state != ProcessState.FINISHED
            ]

    def block_process(self, pid: int, reason: str = "manual block") -> bool:
        with self._lock:
            process = self._processes.get(pid)
            if process is None or process.state == ProcessState.FINISHED:
                return False
            process.block(reason)
            return True

    def unblock_process(self, pid: int) -> bool:
        with self._lock:
            process = self._processes.get(pid)
            if process is None or process.state != ProcessState.BLOCKED:
                return False
            process.mark_ready()
            return True

    def terminate_process(self, pid: int, current_tick: int = 0) -> bool:
        with self._lock:
            process = self._processes.get(pid)
            if process is None or process.state == ProcessState.FINISHED:
                return False
            process.finish(current_tick)
            return True

    def change_priority(self, pid: int, new_priority: int) -> bool:
        if new_priority <= 0:
            raise ValueError("priority must be greater than zero")
        with self._lock:
            process = self._processes.get(pid)
            if process is None or process.state == ProcessState.FINISHED:
                return False
            process.priority = new_priority
            return True

    def increment_waiting_time(self, exclude_pid: int, ticks: int = 1) -> None:
        with self._lock:
            for process in self._processes.values():
                if process.pid != exclude_pid and process.state == ProcessState.READY:
                    process.waiting_time += ticks

    def has_work(self) -> bool:
        with self._lock:
            return any(
                process.state in {ProcessState.READY, ProcessState.RUNNING}
                for process in self._processes.values()
            )

