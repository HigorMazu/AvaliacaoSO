from __future__ import annotations

import re
import sys
import textwrap
from pathlib import Path


PAGE_WIDTH = 595
PAGE_HEIGHT = 842
MARGIN = 54
BODY_SIZE = 10
H1_SIZE = 18
H2_SIZE = 14
LINE_GAP = 4


def clean_markdown_line(line: str) -> tuple[str, int, bool]:
    stripped = line.rstrip()
    if not stripped:
        return "", BODY_SIZE, False
    if stripped == "---":
        return "", BODY_SIZE, False
    if stripped.startswith("# "):
        return stripped[2:].strip(), H1_SIZE, True
    if stripped.startswith("## "):
        return stripped[3:].strip(), H2_SIZE, True
    if stripped.startswith("### "):
        return stripped[4:].strip(), 12, True
    if stripped.startswith("- [x] "):
        return "[x] " + stripped[6:].strip(), BODY_SIZE, False
    if stripped.startswith("- "):
        return "- " + stripped[2:].strip(), BODY_SIZE, False
    if stripped.startswith("> "):
        return stripped[2:].strip(), BODY_SIZE, False
    if stripped.startswith("```"):
        return "", BODY_SIZE, False
    return stripped, BODY_SIZE, False


def escape_pdf_text(text: str) -> str:
    text = text.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")
    return text.encode("cp1252", errors="replace").decode("cp1252")


def wrap_line(text: str, size: int) -> list[str]:
    width = 58 if size >= H1_SIZE else 74 if size >= H2_SIZE else 92
    return textwrap.wrap(text, width=width, break_long_words=False) or [""]


def markdown_to_lines(markdown: str) -> list[tuple[str, int, bool]]:
    output: list[tuple[str, int, bool]] = []
    in_code = False
    for raw in markdown.splitlines():
        if raw.strip().startswith("```"):
            in_code = not in_code
            continue
        if in_code:
            text = raw.rstrip()
            output.append((text, 9, False))
            continue

        text, size, bold = clean_markdown_line(raw)
        if not text:
            output.append(("", BODY_SIZE, False))
            continue
        text = re.sub(r"`([^`]+)`", r"\1", text)
        text = re.sub(r"\*\*([^*]+)\*\*", r"\1", text)
        for index, wrapped in enumerate(wrap_line(text, size)):
            output.append((wrapped, size, bold and index == 0))
    return output


def build_pdf(lines: list[tuple[str, int, bool]]) -> bytes:
    pages: list[list[tuple[str, int, bool]]] = [[]]
    y = PAGE_HEIGHT - MARGIN
    for text, size, bold in lines:
        line_height = size + LINE_GAP
        if y - line_height < MARGIN:
            pages.append([])
            y = PAGE_HEIGHT - MARGIN
        pages[-1].append((text, size, bold))
        y -= line_height

    objects: list[bytes] = []
    page_object_ids: list[int] = []

    def add_object(data: bytes) -> int:
        objects.append(data)
        return len(objects)

    font_regular = add_object(b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>")
    font_bold = add_object(b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold >>")

    for page in pages:
        commands = ["BT"]
        y = PAGE_HEIGHT - MARGIN
        for text, size, bold in page:
            if not text:
                y -= size + LINE_GAP
                continue
            font = "F2" if bold else "F1"
            commands.append(f"/{font} {size} Tf")
            commands.append(f"1 0 0 1 {MARGIN} {y} Tm")
            commands.append(f"({escape_pdf_text(text)}) Tj")
            y -= size + LINE_GAP
        commands.append("ET")
        stream = "\n".join(commands).encode("cp1252", errors="replace")
        content_id = add_object(
            b"<< /Length " + str(len(stream)).encode("ascii") + b" >>\nstream\n" + stream + b"\nendstream"
        )
        page_id = add_object(
            (
                f"<< /Type /Page /Parent 0 0 R /MediaBox [0 0 {PAGE_WIDTH} {PAGE_HEIGHT}] "
                f"/Resources << /Font << /F1 {font_regular} 0 R /F2 {font_bold} 0 R >> >> "
                f"/Contents {content_id} 0 R >>"
            ).encode("ascii")
        )
        page_object_ids.append(page_id)

    kids = " ".join(f"{page_id} 0 R" for page_id in page_object_ids)
    pages_id = add_object(f"<< /Type /Pages /Kids [{kids}] /Count {len(page_object_ids)} >>".encode("ascii"))
    catalog_id = add_object(f"<< /Type /Catalog /Pages {pages_id} 0 R >>".encode("ascii"))

    fixed_objects = []
    for index, obj in enumerate(objects, start=1):
        if index in page_object_ids:
            obj = obj.replace(b"/Parent 0 0 R", f"/Parent {pages_id} 0 R".encode("ascii"))
        fixed_objects.append(obj)

    pdf = bytearray(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")
    offsets = [0]
    for index, obj in enumerate(fixed_objects, start=1):
        offsets.append(len(pdf))
        pdf.extend(f"{index} 0 obj\n".encode("ascii"))
        pdf.extend(obj)
        pdf.extend(b"\nendobj\n")

    xref_offset = len(pdf)
    pdf.extend(f"xref\n0 {len(fixed_objects) + 1}\n".encode("ascii"))
    pdf.extend(b"0000000000 65535 f \n")
    for offset in offsets[1:]:
        pdf.extend(f"{offset:010d} 00000 n \n".encode("ascii"))
    pdf.extend(
        (
            f"trailer\n<< /Size {len(fixed_objects) + 1} /Root {catalog_id} 0 R >>\n"
            f"startxref\n{xref_offset}\n%%EOF\n"
        ).encode("ascii")
    )
    return bytes(pdf)


def convert_file(source: Path, destination: Path) -> None:
    text = source.read_text(encoding="utf-8")
    lines = markdown_to_lines(text)
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_bytes(build_pdf(lines))


def main() -> int:
    if len(sys.argv) < 3:
        print("Usage: md_to_pdf.py source.md destination.pdf")
        return 2
    convert_file(Path(sys.argv[1]), Path(sys.argv[2]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
