from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Optional


class ProcessState(Enum):
    NEW = "NEW"
    READY = "READY"
    RUNNING = "RUNNING"
    BLOCKED = "BLOCKED"
    FINISHED = "FINISHED"


@dataclass
class RTProcess:
    pid: int
    name: str
    priority: int
    total_time: int
    deadline: int
    quantum: int = 1
    created_at: int = 0
    page_sequence: list[int] = field(default_factory=list)
    remaining_time: int = field(init=False)
    state: ProcessState = ProcessState.NEW
    waiting_time: int = 0
    response_time: Optional[int] = None
    finish_time: Optional[int] = None
    blocked_reason: str = ""
    executed_ticks: int = 0
    current_page_index: int = 0

    def __post_init__(self) -> None:
        if self.total_time <= 0:
            raise ValueError("total_time must be greater than zero")
        if self.deadline <= 0:
            raise ValueError("deadline must be greater than zero")
        if self.quantum <= 0:
            raise ValueError("quantum must be greater than zero")
        if self.priority <= 0:
            raise ValueError("priority must be greater than zero")

        self.remaining_time = self.total_time
        if not self.page_sequence:
            base = self.pid * 10
            self.page_sequence = [base, base + 1, base, base + 2]

    def mark_ready(self) -> None:
        if self.state != ProcessState.FINISHED:
            self.state = ProcessState.READY
            self.blocked_reason = ""

    def mark_running(self, current_tick: int) -> None:
        self.state = ProcessState.RUNNING
        if self.response_time is None:
            self.response_time = current_tick - self.created_at

    def block(self, reason: str) -> None:
        if self.state != ProcessState.FINISHED:
            self.state = ProcessState.BLOCKED
            self.blocked_reason = reason

    def finish(self, current_tick: int) -> None:
        self.state = ProcessState.FINISHED
        self.remaining_time = 0
        self.finish_time = current_tick
        self.blocked_reason = ""

    def execute(self, ticks: int = 1) -> int:
        consumed = min(ticks, self.remaining_time)
        self.remaining_time -= consumed
        self.executed_ticks += consumed
        return consumed

    def next_page(self) -> int:
        page = self.page_sequence[self.current_page_index % len(self.page_sequence)]
        self.current_page_index += 1
        return page

    @property
    def turnaround_time(self) -> Optional[int]:
        if self.finish_time is None:
            return None
        return self.finish_time - self.created_at

    @property
    def missed_deadline(self) -> bool:
        return self.finish_time is not None and self.finish_time > self.deadline

