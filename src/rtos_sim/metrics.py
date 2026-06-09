from __future__ import annotations

from dataclasses import dataclass

from .models import RTProcess


@dataclass
class SchedulingMetrics:
    algorithm: str
    average_waiting_time: float
    average_response_time: float
    average_turnaround_time: float
    throughput: float
    completed_processes: int
    deadlines_met: int
    deadlines_missed: int
    total_processes: int
    final_tick: int


@dataclass
class SchedulingResult:
    algorithm: str
    processes: list[RTProcess]
    metrics: SchedulingMetrics
    memory_stats: dict[str, float | int | str]
    events: list[str]


def calculate_metrics(
    algorithm: str,
    processes: list[RTProcess],
    final_tick: int,
) -> SchedulingMetrics:
    total = len(processes)
    completed = [process for process in processes if process.finish_time is not None]
    response_values = [
        process.response_time for process in processes if process.response_time is not None
    ]
    turnaround_values = [
        process.turnaround_time
        for process in completed
        if process.turnaround_time is not None
    ]
    deadlines_met = sum(
        1
        for process in completed
        if process.finish_time is not None and process.finish_time <= process.deadline
    )
    deadlines_missed = sum(
        1
        for process in processes
        if (
            process.finish_time is not None
            and process.finish_time > process.deadline
        )
        or (
            process.finish_time is None
            and final_tick > process.deadline
        )
    )

    return SchedulingMetrics(
        algorithm=algorithm,
        average_waiting_time=_average([process.waiting_time for process in processes]),
        average_response_time=_average(response_values),
        average_turnaround_time=_average(turnaround_values),
        throughput=round(len(completed) / final_tick, 2) if final_tick > 0 else 0.0,
        completed_processes=len(completed),
        deadlines_met=deadlines_met,
        deadlines_missed=deadlines_missed,
        total_processes=total,
        final_tick=final_tick,
    )


def format_metrics(metrics: SchedulingMetrics) -> list[str]:
    return [
        "Advanced statistics:",
        f"- Average waiting time: {metrics.average_waiting_time:.2f}",
        f"- Average response time: {metrics.average_response_time:.2f}",
        f"- Average turnaround time: {metrics.average_turnaround_time:.2f}",
        f"- Throughput: {metrics.throughput:.2f} process/tick",
        f"- Completed processes: {metrics.completed_processes}/{metrics.total_processes}",
        f"- Deadlines met: {metrics.deadlines_met}",
        f"- Deadlines missed: {metrics.deadlines_missed}",
    ]


def format_comparison_table(results: list[SchedulingResult]) -> list[str]:
    lines = [
        "Algorithm    | Avg Wait | Avg Resp | Avg Turn | Throughput | Done | Met | Missed",
        "-------------+----------+----------+----------+------------+------+-----+-------",
    ]
    for result in results:
        metric = result.metrics
        lines.append(
            f"{metric.algorithm:<12} | "
            f"{metric.average_waiting_time:>8.2f} | "
            f"{metric.average_response_time:>8.2f} | "
            f"{metric.average_turnaround_time:>8.2f} | "
            f"{metric.throughput:>10.2f} | "
            f"{metric.completed_processes:>4} | "
            f"{metric.deadlines_met:>3} | "
            f"{metric.deadlines_missed:>6}"
        )
    return lines


def automatic_conclusion(results: list[SchedulingResult]) -> str:
    if not results:
        return "No scheduling results were available for analysis."

    best_deadline = max(results, key=lambda item: (item.metrics.deadlines_met, item.metrics.throughput))
    best_wait = min(results, key=lambda item: item.metrics.average_waiting_time)
    best_response = min(results, key=lambda item: item.metrics.average_response_time)

    return (
        f"{best_deadline.metrics.algorithm} had the best deadline result "
        f"({best_deadline.metrics.deadlines_met} met). "
        f"{best_wait.metrics.algorithm} had the lowest average waiting time "
        f"({best_wait.metrics.average_waiting_time:.2f}). "
        f"{best_response.metrics.algorithm} had the lowest average response time "
        f"({best_response.metrics.average_response_time:.2f})."
    )


def _average(values: list[int | float | None]) -> float:
    clean = [value for value in values if value is not None]
    return round(sum(clean) / len(clean), 2) if clean else 0.0
