from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import textwrap
import zlib

try:
    from PIL import Image, ImageDraw, ImageFont
except Exception:  # pragma: no cover - only used when optional dependency is absent.
    Image = None
    ImageDraw = None
    ImageFont = None

from .demo import TASKS, format_process_table, run_scheduling_collect
from .metrics import (
    SchedulingResult,
    automatic_conclusion,
    calculate_metrics,
    format_comparison_table,
    format_metrics,
)
from .process_manager import ProcessManager


ALGORITHMS = ["fifo", "rr", "priority", "edf", "sjf"]


@dataclass
class SessionChart:
    path: Path
    title: str
    width: int
    height: int
    rgb: bytes
    values: list[tuple[str, float]]


def compare_all_schedulers(max_ticks: int = 60) -> list[SchedulingResult]:
    return [run_scheduling_collect(algorithm, max_ticks=max_ticks) for algorithm in ALGORITHMS]


def format_automatic_comparison(results: list[SchedulingResult]) -> str:
    lines = ["Comparacao de escalonadores", ""]
    lines.extend(format_comparison_table(results))
    lines.append("")
    lines.append("Conclusao automatica:")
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
        f"Relatorio gerado: {pdf_path}",
        f"Graficos gerados: {len(chart_paths)}",
    ]
    if not chart_paths:
        lines.append("Matplotlib nao esta instalado; instale as dependencias para gerar graficos comparativos.")
    else:
        lines.extend(f"- {path}" for path in chart_paths)
    return "\n".join(lines)


def generate_session_report(
    manager: ProcessManager,
    output_dir: str = "reports",
    algorithm_label: str = "Sessao atual",
) -> str:
    destination = Path(output_dir)
    destination.mkdir(parents=True, exist_ok=True)
    processes = manager.list_processes()
    pids = [process.pid for process in processes]

    if not processes:
        return "Nenhum processo na sessao atual. Crie ou carregue processos antes de gerar o relatorio."

    final_tick = max((process.finish_time or process.executed_ticks for process in processes), default=0)
    metrics = calculate_metrics(algorithm_label, processes, final_tick)
    chart_paths, charts, chart_messages = _generate_session_charts(processes, metrics, destination)
    pdf_path = destination / "rtos_session_report.pdf"
    page_count = _write_session_pdf_report(
        pdf_path,
        processes,
        metrics,
        pids,
        charts,
        chart_messages,
    )

    return "\n".join(
        [
            f"Relatorio gerado: {pdf_path}",
            f"Processos incluidos no relatorio: {len(processes)}",
            "PIDs utilizados: " + ", ".join(str(pid) for pid in pids),
            f"Graficos gerados: {len(chart_paths)}",
            *[f"- {path}" for path in chart_paths],
            *[f"Valores de {chart.title}: {_format_chart_values(chart.values)}" for chart in charts],
            *[f"Aviso: {message}" for message in chart_messages],
            f"Paginas do PDF: {page_count}",
        ]
    )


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
        ("average_waiting_time", "Tempo Medio de Espera", "avg_waiting_time.png", "Tempo medio"),
        ("average_response_time", "Tempo Medio de Resposta", "avg_response_time.png", "Tempo medio"),
        ("average_turnaround_time", "Tempo Medio de Turnaround", "avg_turnaround.png", "Tempo medio"),
        ("throughput", "Throughput", "throughput.png", "Processos por tick"),
        ("deadlines_met", "Deadlines Cumpridas", "deadlines_met.png", "Quantidade"),
    ]
    labels = [result.metrics.algorithm for result in results]
    paths: list[Path] = []
    for attr, title, filename, ylabel in chart_specs:
        values = [getattr(result.metrics, attr) for result in results]
        path = destination / filename
        plt.figure(figsize=(8, 4.5))
        bars = plt.bar(labels, values, color="#2f6f73", label="Valor medido")
        plt.title(title)
        plt.xlabel("Algoritmo")
        plt.ylabel(ylabel)
        plt.legend()
        for bar, value in zip(bars, values):
            plt.text(
                bar.get_x() + bar.get_width() / 2,
                bar.get_height(),
                f"{value:.2f}",
                ha="center",
                va="bottom",
                fontsize=8,
            )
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
        "RTOS Simulator - Relatorio de Escalonadores",
        "",
        "Cenario executado:",
    ]
    for name, priority, total, deadline, quantum, pages in TASKS:
        lines.append(
            f"- {name}: prioridade={priority}, tempo={total}, deadline={deadline}, "
            f"quantum={quantum}, paginas={pages}"
        )

    lines.append("")
    lines.append("Metricas comparativas:")
    lines.extend(format_comparison_table(results))
    lines.append("")
    lines.append("Conclusao automatica:")
    lines.append(automatic_conclusion(results))

    for result in results:
        lines.append("")
        lines.append(f"Algoritmo utilizado: {result.metrics.algorithm}")
        lines.extend(format_process_table(result.processes))
        lines.append("")
        lines.extend(format_metrics(result.metrics))
        lines.append(f"Estatisticas de memoria: {result.memory_stats}")

    lines.append("")
    lines.append("Graficos gerados:")
    if chart_paths:
        lines.extend(f"- {path}" for path in chart_paths)
    else:
        lines.append("- As imagens dos graficos nao foram geradas porque matplotlib nao esta instalado.")

    _write_simple_pdf(path, lines)


def _write_session_pdf_report(
    path: Path,
    processes,
    metrics,
    pids: list[int],
    charts: list[SessionChart],
    chart_messages: list[str],
) -> int:
    lines = [
        "RTOS Simulator - Relatorio da Sessao Atual",
        "",
        f"Processos incluidos no relatorio: {len(processes)}",
        "PIDs utilizados: " + ", ".join(str(pid) for pid in pids),
        "",
        "Cenario executado:",
        "Este relatorio usa somente os processos armazenados na sessao atual da aplicacao.",
        "Nenhum cenario demo ou lista interna de processos foi usada.",
        "",
        "Tabela final de processos:",
        *format_process_table(processes),
        "",
        *format_metrics(metrics),
        "",
        "Estados finais:",
        *[
            f"- PID {process.pid}: {process.name} -> {_state_label(process.state.value)}"
            for process in processes
        ],
        "",
        "Graficos gerados:",
        *([f"- {chart.path}" for chart in charts] if charts else ["- Nenhuma imagem de grafico foi gerada."]),
        *[f"- Valores de {chart.title}: {_format_chart_values(chart.values)}" for chart in charts],
        *[f"- {message}" for message in chart_messages],
        "",
        "Conclusao automatica:",
        _session_conclusion(metrics),
    ]
    return _write_pdf_with_images(path, lines, charts)


def _session_conclusion(metrics) -> str:
    if metrics.completed_processes == 0:
        return "Nenhum processo foi finalizado ainda; execute o escalonador antes de usar metricas finais de desempenho."
    return (
        f"A sessao atual finalizou {metrics.completed_processes}/{metrics.total_processes} processos, "
        f"cumpriu {metrics.deadlines_met} deadlines e perdeu {metrics.deadlines_missed}. "
        f"O tempo medio de espera foi {metrics.average_waiting_time:.2f}, o tempo medio de resposta foi "
        f"{metrics.average_response_time:.2f} e o turnaround medio foi {metrics.average_turnaround_time:.2f}."
    )


def _generate_session_charts(processes, metrics, destination: Path) -> tuple[list[Path], list[SessionChart], list[str]]:
    charts: list[SessionChart] = []
    messages: list[str] = []
    executed = [process for process in processes if process.executed_ticks > 0 or process.response_time is not None or process.finish_time is not None]

    if not executed:
        return (
            [],
            [],
            [
                "Nenhum processo foi executado ainda. Execute um escalonador na opcao 8 antes de gerar graficos de desempenho."
            ],
        )

    def add_chart(filename: str, title: str, values) -> None:
        clean = [(label, value) for label, value in values if value is not None]
        if not clean:
            messages.append(f"{title}: dados insuficientes para gerar grafico.")
            return
        labels = [label for label, _ in clean]
        numbers = [float(value) for _, value in clean]
        path = destination / filename
        try:
            chart = _render_bar_chart(path, title, labels, numbers)
            charts.append(chart)
        except RuntimeError as exc:
            messages.append(str(exc))

    add_chart(
        "session_waiting_time.png",
        "Tempo Medio de Espera por Processo",
        [(_process_chart_label(process), process.waiting_time) for process in executed],
    )
    add_chart(
        "session_response_time.png",
        "Tempo Medio de Resposta por Processo",
        [(_process_chart_label(process), process.response_time) for process in executed],
    )
    add_chart(
        "session_turnaround.png",
        "Tempo de Turnaround por Processo",
        [(_process_chart_label(process), process.turnaround_time) for process in executed],
    )
    add_chart(
        "session_deadline_status.png",
        "Cumprimento de Deadlines",
        [
            (
                _process_chart_label(process),
                1 if process.finish_time is not None and process.finish_time <= process.deadline else 0,
            )
            for process in processes
            if process.finish_time is not None
        ],
    )
    add_chart(
        "session_summary_metrics.png",
        "Resumo das Metricas da Sessao",
        [
            ("Espera Media", metrics.average_waiting_time),
            ("Resposta Media", metrics.average_response_time),
            ("Turnaround Medio", metrics.average_turnaround_time),
            ("Throughput x100", metrics.throughput * 100),
            ("Deadlines Cumpridas", metrics.deadlines_met),
            ("Deadlines Perdidas", metrics.deadlines_missed),
        ],
    )
    return [chart.path for chart in charts], charts, messages


def _render_bar_chart(path: Path, title: str, labels: list[str], values: list[float]) -> SessionChart:
    if Image is None or ImageDraw is None:
        raise RuntimeError(
            "Graficos da sessao nao foram gerados porque Pillow nao esta instalado. "
            "Instale as dependencias com: pip install -r requirements.txt"
        )
    needs_wrapped_labels = len(labels) > 4 or any(len(label) > 14 for label in labels)
    wrapped_labels = [_wrap_label(label, width=18) for label in labels]
    max_label_lines = max((len(lines) for lines in wrapped_labels), default=1)
    width = max(1100, 170 * len(labels) + 260)
    label_area_height = max(96, 32 + max_label_lines * 16)
    height = 520 + label_area_height if needs_wrapped_labels else 570
    margin_left = 78
    margin_right = 60
    margin_top = 112
    margin_bottom = label_area_height if needs_wrapped_labels else 96
    image = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(image)
    font_title = _load_font(26, bold=True)
    font_label = _load_font(16)
    font_small = _load_font(13)
    font_value = _load_font(14, bold=True)
    axis_color = (30, 30, 30)
    grid_color = (225, 225, 225)
    bar_color = (47, 111, 115)
    plot_left = margin_left
    plot_right = width - margin_right
    plot_top = margin_top
    plot_bottom = height - margin_bottom
    max_value = max(max(values), 1.0)

    draw.text((width // 2, 18), title, fill=(20, 20, 20), font=font_title, anchor="ma")
    x_label = "Processos / Indicadores"
    y_label = _friendly_y_label(title)
    draw.text((width // 2, height - 28), x_label, fill=axis_color, font=font_label, anchor="ma")
    draw.text((plot_left, plot_top - 30), y_label, fill=axis_color, font=font_label, anchor="la")

    legend_text = "Valor medido na sessao atual"
    legend_width = 18 + 10 + _text_width(draw, legend_text, font_small)
    legend_x = max(margin_left, width - margin_right - legend_width)
    legend_y = 66
    draw.rectangle((legend_x, legend_y, legend_x + 18, legend_y + 18), fill=bar_color)
    draw.text((legend_x + 28, legend_y + 1), legend_text, fill=axis_color, font=font_small)

    for tick in range(6):
        y = int(plot_bottom - (plot_bottom - plot_top) * tick / 5)
        draw.line((plot_left, y, plot_right, y), fill=grid_color, width=1)
        tick_value = max_value * tick / 5
        draw.text((plot_left - 8, y), f"{tick_value:.1f}", fill=axis_color, font=font_small, anchor="rm")
    draw.line((plot_left, plot_top, plot_left, plot_bottom), fill=axis_color, width=2)
    draw.line((plot_left, plot_bottom, plot_right, plot_bottom), fill=axis_color, width=2)

    count = len(values)
    slot = max(1, (plot_right - plot_left) // count)
    for index, value in enumerate(values):
        bar_height = int((plot_bottom - plot_top) * (value / max_value))
        x1 = plot_left + index * slot + max(4, slot // 8)
        x2 = plot_left + (index + 1) * slot - max(4, slot // 8)
        y1 = plot_bottom - bar_height
        draw.rectangle((x1, y1, x2, plot_bottom), fill=bar_color)
        value_text = f"{value:.2f}"
        value_y = y1 - 22
        if value_y < plot_top + 4:
            value_y = y1 + 8
            value_fill = (255, 255, 255) if bar_height > 28 else (20, 20, 20)
        else:
            value_fill = (20, 20, 20)
        draw.text(
            ((x1 + x2) // 2, value_y),
            value_text,
            fill=value_fill,
            font=font_value,
            anchor="ma",
        )
        if needs_wrapped_labels:
            _draw_centered_multiline(
                draw,
                wrapped_labels[index],
                ((x1 + x2) // 2, plot_bottom + 12),
                font_small,
                axis_color,
                line_height=16,
            )
        else:
            draw.text(((x1 + x2) // 2, plot_bottom + 10), labels[index], fill=axis_color, font=font_small, anchor="ma")

    rgb = image.tobytes()
    image.save(path)
    return SessionChart(
        path=path,
        title=title,
        width=width,
        height=height,
        rgb=rgb,
        values=list(zip(labels, values)),
    )


def _friendly_y_label(title: str) -> str:
    if "Deadline" in title:
        return "Quantidade"
    if "Resumo" in title:
        return "Valor"
    return "Tempo (ticks)"


def _process_chart_label(process) -> str:
    return f"PID {process.pid} - {process.name}"


def _wrap_label(label: str, width: int) -> list[str]:
    return textwrap.wrap(label, width=width, break_long_words=False) or [label]


def _text_width(draw, text: str, font) -> int:
    left, _top, right, _bottom = draw.textbbox((0, 0), text, font=font)
    return right - left


def _draw_centered_multiline(draw, lines: list[str], xy: tuple[int, int], font, fill, line_height: int) -> None:
    x, y = xy
    for index, line in enumerate(lines):
        draw.text((x, y + index * line_height), line, fill=fill, font=font, anchor="ma")


def _state_label(value: str) -> str:
    return {
        "NEW": "NOVO",
        "READY": "PRONTO",
        "RUNNING": "EXECUTANDO",
        "BLOCKED": "BLOQUEADO",
        "FINISHED": "FINALIZADO",
    }.get(value, value)


def _format_chart_values(values: list[tuple[str, float]]) -> str:
    return ", ".join(f"{label}={value:.2f}" for label, value in values)


def _load_font(size: int, bold: bool = False):
    candidates = [
        "C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf",
        "C:/Windows/Fonts/calibrib.ttf" if bold else "C:/Windows/Fonts/calibri.ttf",
    ]
    for candidate in candidates:
        if candidate and Path(candidate).exists():
            return ImageFont.truetype(candidate, size)
    return ImageFont.load_default()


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
            "RTOS Simulator - Relatorio de Escalonadores",
            [
                "Cenario executado:",
                *[
                    f"- {name}: prioridade={priority}, tempo={total}, deadline={deadline}, "
                    f"quantum={quantum}, paginas={pages}"
                    for name, priority, total, deadline, quantum, pages in TASKS
                ],
                "",
                "Metricas comparativas:",
                *format_comparison_table(results),
                "",
                "Conclusao automatica:",
                automatic_conclusion(results),
            ],
        )

        for result in results:
            _add_text_page(
                pdf,
                plt,
                f"Algoritmo: {result.metrics.algorithm}",
                [
                    *format_process_table(result.processes),
                    "",
                    *format_metrics(result.metrics),
                    f"Estatisticas de memoria: {result.memory_stats}",
                ],
            )

        for chart_path in chart_paths:
            fig = plt.figure(figsize=(8.27, 11.69))
            image = plt.imread(chart_path)
            plt.imshow(image)
            plt.axis("off")
            plt.title(_friendly_chart_title(chart_path.stem))
            pdf.savefig(fig, bbox_inches="tight")
            plt.close(fig)
    return True


def _friendly_chart_title(stem: str) -> str:
    return {
        "avg_waiting_time": "Tempo Medio de Espera",
        "avg_response_time": "Tempo Medio de Resposta",
        "avg_turnaround": "Tempo Medio de Turnaround",
        "throughput": "Throughput",
        "deadlines_met": "Deadlines Cumpridas",
    }.get(stem, stem.replace("_", " ").title())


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


def _write_pdf_with_images(path: Path, lines: list[str], charts: list[SessionChart]) -> int:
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

    text_pages: list[list[str]] = [[]]
    y = page_height - margin
    for line in wrapped:
        if y < margin:
            text_pages.append([])
            y = page_height - margin
        text_pages[-1].append(line)
        y -= line_height

    objects: list[bytes] = []
    page_ids: list[int] = []

    def add(data: bytes) -> int:
        objects.append(data)
        return len(objects)

    font_id = add(b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>")

    for page in text_pages:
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

    for index, chart in enumerate(charts, start=1):
        compressed = zlib.compress(chart.rgb, 9)
        image_id = add(
            (
                f"<< /Type /XObject /Subtype /Image /Width {chart.width} /Height {chart.height} "
                f"/ColorSpace /DeviceRGB /BitsPerComponent 8 /Filter /FlateDecode "
                f"/Length {len(compressed)} >>\nstream\n"
            ).encode("ascii")
            + compressed
            + b"\nendstream"
        )
        scale = min((page_width - 2 * margin) / chart.width, (page_height - 2 * margin) / chart.height)
        draw_w = chart.width * scale
        draw_h = chart.height * scale
        x = (page_width - draw_w) / 2
        y = (page_height - draw_h) / 2
        commands = [
            "q",
            f"{draw_w:.2f} 0 0 {draw_h:.2f} {x:.2f} {y:.2f} cm",
            f"/Im{index} Do",
            "Q",
        ]
        stream = "\n".join(commands).encode("ascii")
        content_id = add(
            b"<< /Length " + str(len(stream)).encode("ascii") + b" >>\nstream\n" + stream + b"\nendstream"
        )
        page_id = add(
            (
                f"<< /Type /Page /Parent 0 0 R /MediaBox [0 0 {page_width} {page_height}] "
                f"/Resources << /XObject << /Im{index} {image_id} 0 R >> >> "
                f"/Contents {content_id} 0 R >>"
            ).encode("ascii")
        )
        page_ids.append(page_id)

    kids = " ".join(f"{page_id} 0 R" for page_id in page_ids)
    pages_id = add(f"<< /Type /Pages /Kids [{kids}] /Count {len(page_ids)} >>".encode("ascii"))
    catalog_id = add(f"<< /Type /Catalog /Pages {pages_id} 0 R >>".encode("ascii"))

    fixed = []
    for obj_index, obj in enumerate(objects, start=1):
        if obj_index in page_ids:
            obj = obj.replace(b"/Parent 0 0 R", f"/Parent {pages_id} 0 R".encode("ascii"))
        fixed.append(obj)

    pdf = bytearray(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")
    offsets = [0]
    for obj_index, obj in enumerate(fixed, start=1):
        offsets.append(len(pdf))
        pdf.extend(f"{obj_index} 0 obj\n".encode("ascii"))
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
    return len(page_ids)


def _escape_pdf(text: str) -> str:
    return (
        text.replace("\\", "\\\\")
        .replace("(", "\\(")
        .replace(")", "\\)")
        .encode("cp1252", errors="replace")
        .decode("cp1252")
    )
