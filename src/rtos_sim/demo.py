from __future__ import annotations

import threading
import time

from .memory import MemoryManager, ReplacementAlgorithm
from .metrics import SchedulingResult, calculate_metrics, format_metrics
from .models import ProcessState
from .process_manager import ProcessManager
from .resources import BoundedBuffer, ResourceManager, SharedCounter, SharedLog
from .schedulers import make_scheduler
from .simulation import ProcessMonitor, SimulationEngine


TASKS = [
    ("Alarme Emergencia", 1, 2, 3, 1, [1, 2, 1]),
    ("Ventilador Mecanico", 1, 4, 7, 1, [3, 4, 3, 5]),
    ("Monitor Cardiaco", 2, 5, 9, 1, [6, 7, 6, 8]),
    ("Controle Medicamentos", 2, 4, 16, 1, [9, 10, 9, 11]),
    ("Tomografia", 4, 7, 13, 2, [12, 13, 14, 12]),
    ("Prontuario Eletronico", 5, 3, 28, 2, [15, 16, 15]),
]


def seed_processes(manager: ProcessManager) -> None:
    for name, priority, total, deadline, quantum, pages in TASKS:
        manager.create_process(
            name=name,
            priority=priority,
            total_time=total,
            deadline=deadline,
            quantum=quantum,
            created_at=0,
            page_sequence=pages,
        )


def run_scheduling_demo(algorithm: str = "rr", max_ticks: int = 40) -> str:
    manager = ProcessManager()
    seed_processes(manager)
    return run_scheduler_on_manager(manager, algorithm, max_ticks)


def run_scheduler_on_manager(
    manager: ProcessManager,
    algorithm: str = "rr",
    max_ticks: int = 40,
) -> str:
    result = run_scheduler_collect_on_manager(manager, algorithm, max_ticks)
    if result is None:
        return "Nao ha processos pendentes para escalonar."

    lines = [f"Demonstracao do escalonador: {result.algorithm}", ""]
    lines.extend(format_process_table(result.processes))
    lines.append("")
    lines.extend(format_metrics(result.metrics))
    lines.append("")
    lines.append(f"Estatisticas de memoria: {result.memory_stats}")
    lines.append("")
    lines.append("Ultimos eventos:")
    lines.extend(f"- {item}" for item in result.events[-14:])
    return "\n".join(lines)


def run_scheduling_collect(algorithm: str = "rr", max_ticks: int = 40) -> SchedulingResult:
    manager = ProcessManager()
    seed_processes(manager)
    result = run_scheduler_collect_on_manager(manager, algorithm, max_ticks)
    if result is None:
        raise RuntimeError("o cenario padrao nao criou processos")
    return result


def run_scheduler_collect_on_manager(
    manager: ProcessManager,
    algorithm: str = "rr",
    max_ticks: int = 40,
) -> SchedulingResult | None:
    log = SharedLog()
    memory = MemoryManager(frame_count=4, algorithm=ReplacementAlgorithm.LRU)
    stop_monitor = threading.Event()
    scheduler = make_scheduler(algorithm)
    monitor = ProcessMonitor(manager, memory, log, stop_monitor)
    engine = SimulationEngine(
        manager,
        scheduler,
        memory,
        log,
        max_ticks=max_ticks,
        tick_delay=0.01,
    )

    if not manager.unfinished_processes():
        return None

    monitor.start()
    engine.start()
    engine.join()
    stop_monitor.set()
    monitor.join(timeout=1)

    processes = manager.list_processes()
    metrics = calculate_metrics(scheduler.label, processes, engine.current_tick)
    return SchedulingResult(
        algorithm=scheduler.label,
        processes=processes,
        metrics=metrics,
        memory_stats=memory.stats(),
        events=log.records(),
    )


def compare_schedulers() -> str:
    from .reporting import compare_all_schedulers, format_automatic_comparison

    return format_automatic_comparison(compare_all_schedulers(max_ticks=60))


def run_race_condition_demo(workers: int = 6, repetitions: int = 120) -> str:
    expected = workers * repetitions

    unsafe_counter = SharedCounter()
    unsafe_threads = [
        threading.Thread(target=unsafe_counter.increment_unsafe, args=(repetitions,))
        for _ in range(workers)
    ]
    for thread in unsafe_threads:
        thread.start()
    for thread in unsafe_threads:
        thread.join()

    safe_counter = SharedCounter()
    safe_threads = [
        threading.Thread(target=safe_counter.increment_safe, args=(repetitions,))
        for _ in range(workers)
    ]
    for thread in safe_threads:
        thread.start()
    for thread in safe_threads:
        thread.join()

    return "\n".join(
        [
            "Demonstracao de condicao de corrida e Mutex",
            f"Valor esperado: {expected}",
            f"Contador sem Mutex: {unsafe_counter.value}",
            f"Contador com Mutex: {safe_counter.value}",
            "A versao sem Mutex perde incrementos porque leitura/escrita formam uma regiao critica.",
        ]
    )


def run_producer_consumer_demo() -> str:
    log = SharedLog()
    buffer = BoundedBuffer(capacity=3, log=log)

    def producer(name: str, prefix: str) -> None:
        for index in range(3):
            time.sleep(0.01)
            buffer.produce(name, f"{prefix}-{index}")

    def consumer(name: str) -> None:
        for _ in range(3):
            time.sleep(0.02)
            buffer.consume(name)

    threads = [
        threading.Thread(target=producer, args=("sensor-A", "vital")),
        threading.Thread(target=producer, args=("sensor-B", "alarm")),
        threading.Thread(target=consumer, args=("dispatcher-1",)),
        threading.Thread(target=consumer, args=("dispatcher-2",)),
    ]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()

    return "\n".join(["Demonstracao produtor-consumidor com Semaphore", *log.records()])


def run_deadlock_demo() -> str:
    log = SharedLog()
    manager = ResourceManager(["ventilator", "bed"], log)
    attempts = []
    barrier = threading.Barrier(2)
    t1 = threading.Thread(
        target=manager.unsafe_two_resource_task,
        args=("process-1", "ventilator", "bed", attempts, barrier),
    )
    t2 = threading.Thread(
        target=manager.unsafe_two_resource_task,
        args=("process-2", "bed", "ventilator", attempts, barrier),
    )
    t1.start()
    t2.start()
    t1.join()
    t2.join()

    manager.acquire_in_order("safe-process-1", ["ventilator", "bed"])
    manager.acquire_in_order("safe-process-2", ["bed", "ventilator"])

    lines = ["Simulacao e prevencao de Deadlock"]
    for attempt in attempts:
        lines.append(
            f"{attempt.worker} -> {attempt.resource}: acquired={attempt.acquired} ({attempt.detail})"
        )
    lines.append("")
    lines.append("Log de prevencao com bloqueio ordenado:")
    lines.extend(log.records())
    return "\n".join(lines)


def run_memory_demo() -> str:
    sequence = [1, 2, 3, 1, 4, 5, 1, 2, 6, 1, 2, 3]
    reports = ["Demonstracao de paginacao de memoria (FIFO x LRU)", f"Sequencia de paginas: {sequence}", ""]
    for algorithm in [ReplacementAlgorithm.FIFO, ReplacementAlgorithm.LRU]:
        memory = MemoryManager(frame_count=3, algorithm=algorithm)
        reports.append(f"Algoritmo: {algorithm.value.upper()}")
        for tick, page in enumerate(sequence):
            event = memory.request_page(pid=1, page=page, tick=tick)
            status = "HIT" if event.hit else "FAULT"
            victim = f", vitima={event.victim}" if event.victim else ""
            reports.append(
                f"t={tick:02d} pagina={page} {status}{victim} quadros={event.frames}"
            )
        reports.append(f"Estatisticas: {memory.stats()}")
        reports.append("")
    return "\n".join(reports)


def run_visual_monitor_demo(algorithm: str = "rr", snapshots: int = 10) -> str:
    manager = ProcessManager()
    seed_processes(manager)
    log = SharedLog()
    memory = MemoryManager(frame_count=4, algorithm=ReplacementAlgorithm.LRU)
    scheduler = make_scheduler(algorithm)
    engine = SimulationEngine(
        manager,
        scheduler,
        memory,
        log,
        max_ticks=40,
        tick_delay=0.05,
    )

    lines = [f"Monitor visual em tempo real: {scheduler.label}", ""]
    engine.start()
    for _ in range(snapshots):
        processes = manager.list_processes()
        ready = [process.pid for process in processes if process.state == ProcessState.READY]
        running = [process.pid for process in processes if process.state == ProcessState.RUNNING]
        current_process = (
            manager.get(engine.current_process_pid)
            if engine.current_process_pid is not None
            else None
        )
        if (
            current_process is not None
            and current_process.state != ProcessState.FINISHED
            and current_process.pid not in running
        ):
            running = [engine.current_process_pid]
        blocked = [process.pid for process in processes if process.state == ProcessState.BLOCKED]
        finished = [process.pid for process in processes if process.state == ProcessState.FINISHED]
        if scheduler.label == "Prioridade":
            queue = [process.pid for process in sorted(manager.ready_processes(), key=lambda item: (item.priority, item.created_at, item.pid))]
        elif scheduler.label == "EDF":
            queue = [process.pid for process in sorted(manager.ready_processes(), key=lambda item: (item.deadline, item.created_at, item.pid))]
        elif scheduler.label == "SJF":
            queue = [process.pid for process in sorted(manager.ready_processes(), key=lambda item: (item.remaining_time, item.created_at, item.pid))]
        else:
            queue = ready

        lines.append(
            f"t={engine.current_tick:02d} "
            f"PRONTO={ready} EXECUTANDO={running} BLOQUEADO={blocked} FINALIZADO={finished}"
        )
        lines.append(f"  fila do escalonador={queue}")
        lines.append(f"  quadros de memoria={memory.frame_names()}")
        lines.append("  recursos compartilhados=log protegido por Mutex; buffer/Semaphore e locks nas opcoes 11/12")
        time.sleep(0.06)
        if not engine.is_alive():
            break

    engine.join()
    lines.append("")
    lines.append("Tabela final de processos:")
    lines.extend(format_process_table(manager.list_processes()))
    return "\n".join(lines)


def run_full_demo(session_manager: ProcessManager | None = None) -> str:
    scheduling_output = run_scheduling_demo("rr")
    if session_manager is not None:
        seed_processes(session_manager)
        scheduling_output = run_scheduler_on_manager(session_manager, "rr")

    parts = [
        "RTOS Simulator - demonstracao automatica completa",
        "=" * 72,
        scheduling_output,
        "=" * 72,
        run_scheduling_demo("edf"),
        "=" * 72,
        compare_schedulers(),
        "=" * 72,
        run_race_condition_demo(),
        "=" * 72,
        run_producer_consumer_demo(),
        "=" * 72,
        run_deadlock_demo(),
        "=" * 72,
        run_memory_demo(),
    ]
    return "\n\n".join(parts)


def format_process_table(processes) -> list[str]:
    lines = [
        "PID | Nome                  | Prio | Estado     | Rem | Espera | Resp | Deadline | Fim",
        "----+-----------------------+------+------------+-----+--------+------+----------+-------",
    ]
    for process in processes:
        response = "-" if process.response_time is None else str(process.response_time)
        finish = "-" if process.finish_time is None else str(process.finish_time)
        lines.append(
            f"{process.pid:>3} | "
            f"{process.name[:21]:<21} | "
            f"{process.priority:>4} | "
            f"{_state_label(process.state.value):<10} | "
            f"{process.remaining_time:>3} | "
            f"{process.waiting_time:>4} | "
            f"{response:>4} | "
            f"{process.deadline:>8} | "
            f"{finish:>6}"
        )
    return lines


def _state_label(state: str) -> str:
    return {
        "NEW": "NOVO",
        "READY": "PRONTO",
        "RUNNING": "EXECUTANDO",
        "BLOCKED": "BLOQUEADO",
        "FINISHED": "FINALIZADO",
    }.get(state, state)
