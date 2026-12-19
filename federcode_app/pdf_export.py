# -*- coding: utf-8 -*-
"""
pdf_export.py – Reiner stdlib-PDF-1.4-Generator für FederCode (3.2.0).

Zweck:     Erzeugt standardkonforme, mehrseitige PDF-1.4-Dateien im DIN-A4-Format
           (595 x 842 pt) komplett ohne Fremdpakete. Unterstützt deutsche Umlaute und
           Sonderzeichen (WinAnsiEncoding / cp1252), automatischen Zeilenumbruch,
           Kopf-/Fußzeile und optionale Zeilennummern.
Schnittstelle:
    build_pdf_bytes(text, title="Unbenannt", *, line_numbers=False, lang="de",
                    font_name="Courier", font_size=9.5, date_str=None) -> bytes
    export_text_to_pdf(text, path, title="Unbenannt", *, line_numbers=False,
                       lang="de", font_name="Courier", font_size=9.5) -> str
Benutzt von: print_actions.py.
"""

from datetime import datetime
from pathlib import Path

PAGE_W, PAGE_H = 595.0, 842.0
MARGIN_L, MARGIN_R, MARGIN_T, MARGIN_B = 48.0, 48.0, 58.0, 54.0

_VALID_FONTS = {"Courier", "Helvetica"}
_UNDEF_CP1252 = {0x81, 0x8D, 0x8F, 0x90, 0x9D}
_CHAR_FALLBACKS = {
    "\u2192": "->", "\u2190": "<-", "\u2194": "<->",
    "\u2264": "<=", "\u2265": ">=", "\u2260": "!=",
    "\u00a0": " ", "\u200b": "", "\ufeff": "",
}


def _to_winansi_bytes(text: str) -> bytes:
    """Kodiert Text nach cp1252 (WinAnsi); unbekannte Zeichen werden sicher '?'."""
    out = bytearray()
    for ch in text.replace("\t", "    "):
        mapped = _CHAR_FALLBACKS.get(ch)
        if mapped is not None:
            out.extend(mapped.encode("cp1252", errors="replace"))
            continue
        if ord(ch) < 32:
            out.append(32)
            continue
        try:
            raw = ch.encode("cp1252")
        except UnicodeEncodeError:
            out.append(ord("?"))
            continue
        out.append(ord("?") if raw[0] in _UNDEF_CP1252 else raw[0])
    return bytes(out)


def _pdf_escape(text: str) -> str:
    """Escaped einen String als gültiges PDF-Literal (...) mit WinAnsi-Oktalwerten."""
    parts = ["("]
    for b in _to_winansi_bytes(text):
        if b in (0x28, 0x29, 0x5C):
            parts.append("\\" + chr(b))
        elif 0x20 <= b <= 0x7E:
            parts.append(chr(b))
        else:
            parts.append(f"\\{b:03o}")
    parts.append(")")
    return "".join(parts)


def _wrap_line(line: str, max_chars: int) -> list[str]:
    """Bricht eine lange Zeile sauber auf max_chars um (bevorzugt an Leerzeichen)."""
    limit = max(8, max_chars)
    rest = line.replace("\t", "    ")
    if len(rest) <= limit:
        return [rest]
    result = []
    while len(rest) > limit:
        cut = rest.rfind(" ", 0, limit + 1)
        if cut < limit // 2:
            result.append(rest[:limit])
            rest = rest[limit:]
        else:
            result.append(rest[:cut])
            rest = rest[cut + 1:]
    result.append(rest)
    return result


def _prepare_lines(text: str, max_chars: int, line_numbers: bool) -> list[str]:
    """Erstellt alle umgebrochenen Druckzeilen, optional mit Zeilennummern-Spalte."""
    raw_lines = text.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    if not line_numbers:
        out = [seg for raw in raw_lines for seg in _wrap_line(raw, max_chars)]
        return out or [""]
    num_w = max(3, len(str(len(raw_lines))))
    body_max = max(12, max_chars - (num_w + 3))
    cont = " " * num_w + " | "
    out = []
    for idx, raw in enumerate(raw_lines, 1):
        wrapped = _wrap_line(raw, body_max)
        out.append(f"{idx:>{num_w}} | {wrapped[0]}")
        out.extend(f"{cont}{extra}" for extra in wrapped[1:])
    return out or [f"{1:>{num_w}} | "]


def _truncate(text: str, max_chars: int) -> str:
    return text if len(text) <= max_chars else text[: max(1, max_chars - 3)] + "..."


def _text_block(font_ref: str, size: float, x: float, y: float, text: str, rgb: str) -> str:
    return (
        f"{rgb} rg\nBT\n/{font_ref} {size:.2f} Tf\n"
        f"1 0 0 1 {x:.2f} {y:.2f} Tm\n{_pdf_escape(text)} Tj\nET"
    )


def _build_page_stream(
    lines: list[str], title: str, date_label: str, page_num: int, total_pages: int,
    *, lang: str, font_size: float, line_height: float,
) -> bytes:
    """Erzeugt den PDF-Content-Stream für eine A4-Seite mit Kopf- und Fußzeile."""
    hdr_y, hdr_rule, ftr_rule, ftr_y = PAGE_H - 34.0, PAGE_H - 42.0, 42.0, 26.0
    date_x = PAGE_W - MARGIN_R - max(60.0, len(date_label) * 4.7)
    page_label = f"Page {page_num} / {total_pages}" if lang == "en" else f"Seite {page_num} / {total_pages}"
    page_x = PAGE_W - MARGIN_R - max(48.0, len(page_label) * 4.8)

    body_cmds = [
        "0.08 0.08 0.08 rg", "BT", f"/F1 {font_size:.2f} Tf", f"{line_height:.2f} TL",
        f"1 0 0 1 {MARGIN_L:.2f} {PAGE_H - MARGIN_T:.2f} Tm",
    ]
    for idx, line in enumerate(lines):
        body_cmds.append(f"{'' if idx == 0 else 'T* '}{_pdf_escape(line)} Tj")
    body_cmds.append("ET")

    cmds = [
        _text_block("F2", 10.0, MARGIN_L, hdr_y, _truncate(title, 62), "0.15 0.15 0.15"),
        _text_block("F3", 8.5, date_x, hdr_y, date_label, "0.40 0.40 0.40"),
        "0.75 0.75 0.75 RG 0.5 w",
        f"{MARGIN_L:.2f} {hdr_rule:.2f} m {PAGE_W - MARGIN_R:.2f} {hdr_rule:.2f} l S",
        f"{MARGIN_L:.2f} {ftr_rule:.2f} m {PAGE_W - MARGIN_R:.2f} {ftr_rule:.2f} l S",
        "\n".join(body_cmds),
        _text_block("F3", 8.5, MARGIN_L, ftr_y, "FederCode", "0.40 0.40 0.40"),
        _text_block("F3", 8.5, page_x, ftr_y, page_label, "0.40 0.40 0.40"),
    ]
    return ("\n".join(cmds) + "\n").encode("ascii")


def build_pdf_bytes(
    text: str, title: str = "Unbenannt", *, line_numbers: bool = False,
    lang: str = "de", font_name: str = "Courier", font_size: float = 9.5,
    date_str: str | None = None,
) -> bytes:
    """Erstellt die vollständigen Bytes einer mehrseitigen PDF-1.4-Datei (DIN A4)."""
    base_font = font_name if font_name in _VALID_FONTS else "Courier"
    size = max(7.0, min(16.0, float(font_size)))
    line_height = round(size * 1.38, 2)
    char_w = size * (0.60 if base_font == "Courier" else 0.52)
    max_chars = max(20, int((PAGE_W - MARGIN_L - MARGIN_R) / char_w))
    lines_per_page = max(1, int((PAGE_H - MARGIN_T - MARGIN_B) / line_height))

    all_lines = _prepare_lines(text or "", max_chars, line_numbers)
    pages_lines = [all_lines[i: i + lines_per_page] for i in range(0, len(all_lines), lines_per_page)] or [[""]]
    date_label = date_str or datetime.now().strftime("%Y-%m-%d %H:%M")
    total_pages = len(pages_lines)
    doc_title = (title or "Unbenannt").strip() or "Unbenannt"

    first_page_obj = 7
    kids = " ".join(f"{first_page_obj + i * 2 + 1} 0 R" for i in range(total_pages))
    objects: list[bytes] = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        f"<< /Type /Pages /Kids [{kids}] /Count {total_pages} >>".encode("ascii"),
        f"<< /Type /Font /Subtype /Type1 /BaseFont /{base_font} /Encoding /WinAnsiEncoding >>".encode("ascii"),
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold /Encoding /WinAnsiEncoding >>",
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >>",
        f"<< /Title {_pdf_escape(doc_title)} /Creator (FederCode) /Producer (FederCode stdlib PDF 1.4) >>".encode("ascii"),
    ]
    for idx, plines in enumerate(pages_lines):
        stream_id = first_page_obj + idx * 2
        stream = _build_page_stream(
            plines, doc_title, date_label, idx + 1, total_pages,
            lang=lang, font_size=size, line_height=line_height,
        )
        objects.append(f"<< /Length {len(stream)} >>\nstream\n".encode("ascii") + stream + b"endstream")
        objects.append(
            f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {int(PAGE_W)} {int(PAGE_H)}] "
            f"/Resources << /Font << /F1 3 0 R /F2 4 0 R /F3 5 0 R >> >> /Contents {stream_id} 0 R >>".encode("ascii")
        )

    buf = bytearray(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")
    offsets = [0]
    for obj_num, body in enumerate(objects, 1):
        offsets.append(len(buf))
        buf.extend(f"{obj_num} 0 obj\n".encode("ascii") + body + b"\nendobj\n")

    xref_pos = len(buf)
    buf.extend(f"xref\n0 {len(objects) + 1}\n0000000000 65535 f \n".encode("ascii"))
    for off in offsets[1:]:
        buf.extend(f"{off:010d} 00000 n \n".encode("ascii"))
    buf.extend(
        f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R /Info 6 0 R >>\n"
        f"startxref\n{xref_pos}\n%%EOF\n".encode("ascii")
    )
    return bytes(buf)


def export_text_to_pdf(
    text: str, path: str | Path, title: str = "Unbenannt", *,
    line_numbers: bool = False, lang: str = "de", font_name: str = "Courier",
    font_size: float = 9.5,
) -> str:
    """Schreibt den Text als mehrseitige PDF-1.4-Datei an den angegebenen Pfad."""
    target = Path(path)
    target.write_bytes(build_pdf_bytes(
        text, title=title, line_numbers=line_numbers, lang=lang,
        font_name=font_name, font_size=font_size,
    ))
    return str(target)
