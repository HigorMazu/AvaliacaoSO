from __future__ import annotations

import threading
import time

from .memory import MemoryManager
from .models import ProcessState
from .process_manager import ProcessManager
from .resources import SharedLog
from .schedulers import Scheduler


class SimulationEngine(threading.Thread):
    def __init__(
        self,
        manager: ProcessManager,
        scheduler: Scheduler,
        memory: MemoryManager,
        log: SharedLog,
        max_ticks: int = 40,
        tick_delay: float = 0.03,
    ) -> None:
        super().__init__(daemon=True)
        self.manager = manager
        self.scheduler = scheduler
        self.memory = memory
        self.log = log
        self.max_ticks = max_ticks
        self.tick_delay = tick_delay
        self.current_tick = 0
        self.current_process_pid: int | None = None
        self.stop_event = threading.Event()

    def run(self) -> None:
        self.log.write(f"escalonador iniciado: {self.scheduler.label}")
        while not self.stop_event.is_set() and self.current_tick < self.max_ticks:
            with self.manager.lock:
                ready = self.manager.ready_processes()
                if not ready:
                    if not self.manager.has_work():
                        break
                    self.log.write(f"t={self.current_tick:02d} CPU ociosa")
                    self.current_tick += 1
                    time.sleep(self.tick_delay)
                    continue

                process = self.scheduler.choose(ready, self.current_tick)
                if process is None:
                    self.current_tick += 1
                    continue

                self.current_process_pid = process.pid
                process.mark_running(self.current_tick)
                event = self.memory.request_page(process.pid, process.next_page(), self.current_tick)
                consumed = process.execute(process.quantum)
                self.manager.increment_waiting_time(process.pid, consumed)
                self.current_tick += consumed

                hit_text = "hit" if event.hit else "fault"
                victim_text = f", victim={event.victim}" if event.victim else ""
                self.log.write(
                    "t={tick:02d} pid={pid} {name} executou {ticks} tick(s), "
                    "restante={remaining}, pagina={page} {hit}{victim}".format(
                        tick=self.current_tick,
                        pid=process.pid,
                        name=process.name,
                        ticks=consumed,
                        remaining=process.remaining_time,
                        page=event.page,
                        hit=hit_text,
                        victim=victim_text,
                    )
                )

                finished = process.remaining_time == 0
                if finished:
                    process.finish(self.current_tick)
                    self.log.write(
                        f"t={self.current_tick:02d} pid={process.pid} finalizado "
                        f"(deadline={process.deadline}, perdida={process.missed_deadline})"
                    )
                else:
                    process.state = ProcessState.READY

                self.log.write(self._state_snapshot())
                self.scheduler.after_execution(process, finished)

            time.sleep(self.tick_delay)
            self.current_process_pid = None
        self.log.write(f"escalonador encerrado no tick {self.current_tick}")

    def stop(self) -> None:
        self.stop_event.set()

    def _state_snapshot(self) -> str:
        states = {
            "READY": [],
            "RUNNING": [],
            "BLOCKED": [],
            "FINISHED": [],
        }
        for process in self.manager.list_processes():
            states[process.state.value].append(process.pid)
        return (
            f"estados PRONTO={states['READY']} EXECUTANDO={states['RUNNING']} "
            f"BLOQUEADO={states['BLOCKED']} FINALIZADO={states['FINISHED']}"
        )


class ProcessMonitor(threading.Thread):
    def __init__(
        self,
        manager: ProcessManager,
        memory: MemoryManager,
        log: SharedLog,
        stop_event: threading.Event,
        interval: float = 0.08,
    ) -> None:
        super().__init__(daemon=True)
        self.manager = manager
        self.memory = memory
        self.log = log
        self.stop_event = stop_event
        self.interval = interval

    def run(self) -> None:
        while not self.stop_event.is_set():
            states: dict[str, int] = {}
            for process in self.manager.list_processes():
                states[process.state.value] = states.get(process.state.value, 0) + 1
            self.log.write(f"monitor estados={states} quadros={self.memory.frame_names()}")
            time.sleep(self.interval)

