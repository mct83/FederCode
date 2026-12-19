# -*- coding: utf-8 -*-
"""
csv_tools.py – CSV-/TSV-Tabellen-Helfer (Formatieren, Sortieren, Spalten-Statistik).

Zweck:     Reine stdlib-Logik (csv) für CSV-/TSV-Daten: automatische Trennzeichen-
           Erkennung (Komma, Semikolon, Tab), Konvertierung in eine sauber ausgerichtete
           Markdown-Tabelle, Spaltensortierung (numerisch inkl. deutschem Komma oder
           alphabetisch) sowie Summen-, Durchschnitts-, Min-, Max- und Anzahl-Berechnung.
Schnittstelle:
    detect_delimiter(text) -> str
    parse_table(text, delimiter=None) -> tuple[str, list[list[str]]]
    to_markdown_table(text, delimiter=None) -> str
    sort_table(text, col_index, numeric=False, descending=False,
               has_header=True, delimiter=None) -> str
    column_stats(text, has_header=True, delimiter=None) -> list[dict]
    format_stats_report(stats) -> str
Benutzt von: csv_dialog.py, tests/test_v33_features.py.
"""

import csv
import io
import re

from .i18n import tr

_NUM_RE = re.compile(r"^[+-]?(?:\d{1,3}(?:\.\d{3})+,\d+|\d+,\d+|\d+(?:\.\d+)?)$")


def parse_number(value: str) -> float | None:
    """Parst Zahlen im deutschen (1.234,56 / 12,5) oder englischen (12.5) Format."""
    s = (value or "").strip().replace(" ", "").replace("€", "").replace("%", "")
    if not s or not _NUM_RE.match(s):
        return None
    if "," in s and "." in s:
        s = s.replace(".", "").replace(",", ".")
    elif "," in s:
        s = s.replace(",", ".")
    try:
        return float(s)
    except ValueError:
        return None


def detect_delimiter(text: str) -> str:
    """Erkennt automatisch das wahrscheinlichste Trennzeichen (',', ';', '\t')."""
    lines = [ln for ln in (text or "").splitlines() if ln.strip()][:20]
    if not lines:
        return ","
    sample = "\n".join(lines)
    counts = {d: sum(ln.count(d) for ln in lines) for d in ("\t", ";", ",")}
    best = max(counts, key=lambda d: counts[d])
    if counts[best] == 0:
        return ","
    try:
        dialect = csv.Sniffer().sniff(sample, delimiters=",;\t")
        if dialect.delimiter in (",", ";", "\t") and counts.get(dialect.delimiter, 0) > 0:
            return dialect.delimiter
    except csv.Error:
        pass
    return best


def parse_table(text: str, delimiter: str | None = None) -> tuple[str, list[list[str]]]:
    """Liest CSV/TSV-Text in (delimiter, rows) ein; füllt ungleich lange Zeilen auf."""
    delim = delimiter or detect_delimiter(text)
    cleaned = (text or "").strip("\r\n")
    if not cleaned:
        return delim, []
    reader = csv.reader(io.StringIO(cleaned), delimiter=delim)
    rows = [list(r) for r in reader if any(cell.strip() for cell in r)]
    if not rows:
        return delim, []
    cols = max(len(r) for r in rows)
    rows = [r + [""] * (cols - len(r)) for r in rows]
    return delim, rows


def _serialize_csv(rows: list[list[str]], delimiter: str) -> str:
    buf = io.StringIO()
    writer = csv.writer(buf, delimiter=delimiter, lineterminator="\n")
    writer.writerows(rows)
    return buf.getvalue().rstrip("\n")


def to_markdown_table(text: str, delimiter: str | None = None) -> str:
    """Formatiert CSV/TSV-Daten als sauber ausgerichtete Markdown-Tabelle."""
    _delim, rows = parse_table(text, delimiter)
    if not rows:
        return ""
    esc = [[c.strip().replace("|", "\\|") for c in row] for row in rows]
    cols = len(esc[0])
    widths = [max(3, max(len(r[i]) for r in esc)) for i in range(cols)]

    def _fmt(row: list[str]) -> str:
        return "| " + " | ".join(row[i].ljust(widths[i]) for i in range(cols)) + " |"

    header = _fmt(esc[0])
    sep = "| " + " | ".join("-" * widths[i] for i in range(cols)) + " |"
    body = [_fmt(r) for r in esc[1:]]
    return "\n".join([header, sep, *body])


def sort_table(
    text: str,
    col_index: int = 0,
    numeric: bool = False,
    descending: bool = False,
    has_header: bool = True,
    delimiter: str | None = None,
) -> str:
    """Sortiert eine CSV/TSV-Tabelle nach einer gewählten Spalte."""
    delim, rows = parse_table(text, delimiter)
    if not rows:
        return ""
    cols = len(rows[0])
    idx = max(0, min(cols - 1, int(col_index)))
    head = [rows[0]] if has_header and len(rows) > 1 else []
    body = rows[1:] if head else list(rows)

    def _key(row: list[str]):
        val = row[idx].strip()
        if numeric:
            num = parse_number(val)
            return (0, num, "") if num is not None else (1, 0.0, val.casefold())
        return (0, 0.0, val.casefold())

    body.sort(key=_key, reverse=bool(descending))
    return _serialize_csv(head + body, delim)


def column_stats(text: str, has_header: bool = True, delimiter: str | None = None) -> list[dict]:
    """Berechnet Anzahl, Summe, Durchschnitt, Min und Max für alle numerischen Spalten."""
    _delim, rows = parse_table(text, delimiter)
    if not rows:
        return []
    cols = len(rows[0])
    names = [rows[0][i].strip() or f"Spalte {i + 1}" for i in range(cols)] if has_header else [
        f"Spalte {i + 1}" for i in range(cols)
    ]
    data = rows[1:] if has_header and len(rows) > 1 else rows
    out = []
    for i in range(cols):
        nums = [n for r in data if (n := parse_number(r[i])) is not None]
        if not nums:
            continue
        total = sum(nums)
        out.append({
            "index": i,
            "name": names[i],
            "count": len(nums),
            "sum": total,
            "avg": total / len(nums),
            "min": min(nums),
            "max": max(nums),
        })
    return out


def format_stats_report(stats: list[dict]) -> str:
    """Formatiert Spalten-Statistiken als übersichtlichen Textbericht."""
    if not stats:
        return tr("Keine numerischen Spalten gefunden.")
    lines = [tr("CSV-Spaltenstatistik:")]
    for st in stats:
        lines.append(
            tr("{name}: Anzahl={count}, Summe={total:.2f}, Durchschnitt={avg:.2f}, Min={lo:.2f}, Max={hi:.2f}",
               name=st["name"], count=st["count"], total=st["sum"],
               avg=st["avg"], lo=st["min"], hi=st["max"])
        )
    return "\n".join(lines)
