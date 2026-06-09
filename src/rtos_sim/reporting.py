from __future__ import annotations

from pathlib import Path
import textwrap

from .demo import TASKS, format_process_table, run_scheduling_collect
from .metrics import (
    SchedulingResult,
    automatic_conclusion,
    format_comparison_table,
    format_metrics,
)


ALGORITHMS = ["fifo", "rr", "priority", "edf", "sjf"]


def compare_all_schedulers(max_ticks: int = 60) -> list[SchedulingResult]:
    return [run_scheduling_collect(algorithm, max_ticks=max_ticks) for algorithm in ALGORITHMS]


def format_automatic_comparison(results: list[SchedulingResult]) -> str:
    lines = ["Automatic scheduler comparison", ""]
    lines.extend(format_comparison_table(results))
    lines.append("")
    lines.append("Automatic conclusion:")
    lines.append(automatic_conclusion(results))
    return "\n".join(lines)


def generate_report_bundle(output_dir: str = "reports") -> str:
    destination = Path(output_dir)
    destination.mkdir(parents=True, exist_ok=True)
    results = compare_all_schedulers()
    chart_paths = _try_generate_matplotlib_charts(results, destination)
    pdf_path = destination / "rtos_scheduler_report.pdf"
    _write_pdf_report(pdf_path, results, chart_paths)

    lines = [
        f"Report generated: {pdf_path}",
        f"Charts generated: {len(chart_paths)}",
    ]
    if not chart_paths:
        lines.append("Matplotlib is not installed; install dependencies to generate chart images.")
    else:
        lines.extend(f"- {path}" for path in chart_paths)
    return "\n".join(lines)


def _try_generate_matplotlib_charts(
    results: list[SchedulingResult],
    destination: Path,
) -> list[Path]:
    try:
        import matplotlib

        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except Exception:
        return []

    chart_specs = [
        ("average_waiting_time", "Tempo medio de espera", "avg_waiting_time.png"),
        ("average_response_time", "Tempo medio de resposta", "avg_response_time.png"),
        ("average_turnaround_time", "Turnaround medio", "avg_turnaround.png"),
        ("throughput", "Throughput", "throughput.png"),
        ("deadlines_met", "Deadlines cumpridas", "deadlines_met.png"),
    ]
    labels = [result.metrics.algorithm for result in results]
    paths: list[Path] = []
    for attr, title, filename in chart_specs:
        values = [getattr(result.metrics, attr) for result in results]
        path = destination / filename
        plt.figure(figsize=(8, 4.5))
        plt.bar(labels, values, color="#2f6f73")
        plt.title(title)
        plt.xlabel("Algoritmo")
        plt.ylabel("Valor")
        plt.tight_layout()
        plt.savefig(path)
        plt.close()
        paths.append(path)
    return paths


def _write_pdf_report(
    path: Path,
    results: list[SchedulingResult],
    chart_paths: list[Path],
) -> None:
    if chart_paths and _try_write_matplotlib_pdf_report(path, results, chart_paths):
        return

    lines = [
        "RTOS Simulator - Scheduler Report",
        "",
        "Scenario executed:",
    ]
    for name, priority, total, deadline, quantum, pages in TASKS:
        lines.append(
            f"- {name}: priority={priority}, time={total}, deadline={deadline}, "
            f"quantum={quantum}, pages={pages}"
        )

    lines.append("")
    lines.append("Comparison metrics:")
    lines.extend(format_comparison_table(results))
    lines.append("")
    lines.append("Automatic conclusion:")
    lines.append(automatic_conclusion(results))

    for result in results:
        lines.append("")
        lines.append(f"Algorithm used: {result.metrics.algorithm}")
        lines.extend(format_process_table(result.processes))
        lines.append("")
        lines.extend(format_metrics(result.metrics))
        lines.append(f"Memory stats: {result.memory_stats}")

    lines.append("")
    lines.append("Generated charts:")
    if chart_paths:
        lines.extend(f"- {path}" for path in chart_paths)
    else:
        lines.append("- Chart images were not generated because matplotlib is not installed.")

    _write_simple_pdf(path, lines)


def _try_write_matplotlib_pdf_report(
    path: Path,
    results: list[SchedulingResult],
    chart_paths: list[Path],
) -> bool:
    try:
        import matplotlib

        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        from matplotlib.backends.backend_pdf import PdfPages
    except Exception:
        return False

    with PdfPages(path) as pdf:
        _add_text_page(
            pdf,
            plt,
            "RTOS Simulator - Scheduler Report",
            [
                "Scenario executed:",
                *[
                    f"- {name}: priority={priority}, time={total}, deadline={deadline}, "
                    f"quantum={quantum}, pages={pages}"
                    for name, priority, total, deadline, quantum, pages in TASKS
                ],
                "",
                "Comparison metrics:",
                *format_comparison_table(results),
                "",
                "Automatic conclusion:",
                automatic_conclusion(results),
            ],
        )

        for result in results:
            _add_text_page(
                pdf,
                plt,
                f"Algorithm: {result.metrics.algorithm}",
                [
                    *format_process_table(result.processes),
                    "",
                    *format_metrics(result.metrics),
                    f"Memory stats: {result.memory_stats}",
                ],
            )

        for chart_path in chart_paths:
            fig = plt.figure(figsize=(8.27, 11.69))
            image = plt.imread(chart_path)
            plt.imshow(image)
            plt.axis("off")
            plt.title(chart_path.stem.replace("_", " ").title())
            pdf.savefig(fig, bbox_inches="tight")
            plt.close(fig)
    return True


def _add_text_page(pdf, plt, title: str, lines: list[str]) -> None:
    fig = plt.figure(figsize=(8.27, 11.69))
    fig.text(0.08, 0.95, title, fontsize=16, weight="bold", va="top")
    y = 0.91
    for line in lines:
        for wrapped in textwrap.wrap(line, width=100, break_long_words=False) or [""]:
            fig.text(0.08, y, wrapped, fontsize=8.5, family="monospace", va="top")
            y -= 0.018
            if y < 0.06:
                pdf.savefig(fig, bbox_inches="tight")
                plt.close(fig)
                fig = plt.figure(figsize=(8.27, 11.69))
                y = 0.95
    pdf.savefig(fig, bbox_inches="tight")
    plt.close(fig)


def _write_simple_pdf(path: Path, lines: list[str]) -> None:
    page_width = 595
    page_height = 842
    margin = 48
    body_size = 9
    line_height = 13
    wrapped: list[str] = []
    for line in lines:
        if not line:
            wrapped.append("")
            continue
        wrapped.extend(textwrap.wrap(line, width=96, break_long_words=False) or [""])

    pages: list[list[str]] = [[]]
    y = page_height - margin
    for line in wrapped:
        if y < margin:
            pages.append([])
            y = page_height - margin
        pages[-1].append(line)
        y -= line_height

    objects: list[bytes] = []
    page_ids: list[int] = []

    def add(data: bytes) -> int:
        objects.append(data)
        return len(objects)

    font_id = add(b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>")
    for page in pages:
        commands = ["BT", f"/F1 {body_size} Tf"]
        y = page_height - margin
        for line in page:
            commands.append(f"1 0 0 1 {margin} {y} Tm")
            commands.append(f"({_escape_pdf(line)}) Tj")
            y -= line_height
        commands.append("ET")
        stream = "\n".join(commands).encode("cp1252", errors="replace")
        content_id = add(
            b"<< /Length " + str(len(stream)).encode("ascii") + b" >>\nstream\n" + stream + b"\nendstream"
        )
        page_id = add(
            (
                f"<< /Type /Page /Parent 0 0 R /MediaBox [0 0 {page_width} {page_height}] "
                f"/Resources << /Font << /F1 {font_id} 0 R >> >> /Contents {content_id} 0 R >>"
            ).encode("ascii")
        )
        page_ids.append(page_id)

    kids = " ".join(f"{page_id} 0 R" for page_id in page_ids)
    pages_id = add(f"<< /Type /Pages /Kids [{kids}] /Count {len(page_ids)} >>".encode("ascii"))
    catalog_id = add(f"<< /Type /Catalog /Pages {pages_id} 0 R >>".encode("ascii"))

    fixed = []
    for index, obj in enumerate(objects, start=1):
        if index in page_ids:
            obj = obj.replace(b"/Parent 0 0 R", f"/Parent {pages_id} 0 R".encode("ascii"))
        fixed.append(obj)

    pdf = bytearray(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")
    offsets = [0]
    for index, obj in enumerate(fixed, start=1):
        offsets.append(len(pdf))
        pdf.extend(f"{index} 0 obj\n".encode("ascii"))
        pdf.extend(obj)
        pdf.extend(b"\nendobj\n")

    xref = len(pdf)
    pdf.extend(f"xref\n0 {len(fixed) + 1}\n".encode("ascii"))
    pdf.extend(b"0000000000 65535 f \n")
    for offset in offsets[1:]:
        pdf.extend(f"{offset:010d} 00000 n \n".encode("ascii"))
    pdf.extend(
        (
            f"trailer\n<< /Size {len(fixed) + 1} /Root {catalog_id} 0 R >>\n"
            f"startxref\n{xref}\n%%EOF\n"
        ).encode("ascii")
    )
    path.write_bytes(bytes(pdf))


def _escape_pdf(text: str) -> str:
    return (
        text.replace("\\", "\\\\")
        .replace("(", "\\(")
        .replace(")", "\\)")
        .encode("cp1252", errors="replace")
        .decode("cp1252")
    )
