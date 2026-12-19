# -*- coding: utf-8 -*-
"""
format_tools.py – Reine Logik: JSON- und XML-Werkzeuge (Formatieren, Minifizieren, Prüfen, 2.5.0).

Zweck:     Ohne GUI testbar, 100 % Standardbibliothek (json, xml.etree.ElementTree).
           Liefert einheitliche FormatResult-Objekte inkl. 1-basierter Fehler-Zeile
           und -Spalte, damit der Editor den Cursor direkt an die Fehlerstelle setzt.
Schnittstelle:
    FormatResult(ok, text, message, line, col)
    format_json(text, indent=2) -> FormatResult
    minify_json(text) -> FormatResult
    validate_json(text) -> FormatResult
    format_xml(text, indent="  ") -> FormatResult
    minify_xml(text) -> FormatResult
    validate_xml(text) -> FormatResult
Benutzt von: format_actions.py.
"""

from dataclasses import dataclass
import json
import re
import xml.etree.ElementTree as ET

_XML_DECL_RX = re.compile(r"^\s*(<\?xml[^?]*\?>)", re.IGNORECASE)


@dataclass(frozen=True)
class FormatResult:
    ok: bool
    text: str = ""
    message: str = ""
    line: int | None = None
    col: int | None = None


def _parse_json(text: str):
    try:
        return json.loads(text), None
    except json.JSONDecodeError as e:
        return None, FormatResult(False, "", e.msg, e.lineno, e.colno)


def format_json(text: str, indent: int = 2) -> FormatResult:
    obj, err = _parse_json(text)
    if err:
        return err
    out = json.dumps(obj, indent=indent, ensure_ascii=False) + "\n"
    return FormatResult(True, out)


def minify_json(text: str) -> FormatResult:
    obj, err = _parse_json(text)
    if err:
        return err
    out = json.dumps(obj, separators=(",", ":"), ensure_ascii=False)
    return FormatResult(True, out)


def validate_json(text: str) -> FormatResult:
    _obj, err = _parse_json(text)
    return err if err else FormatResult(True)


def _extract_xml_decl(text: str) -> str:
    m = _XML_DECL_RX.match(text)
    return m.group(1) if m else ""


def _strip_xml_ws(elem: ET.Element):
    """Reine Einrückungs-Leerzeichen zwischen Tags entfernen; Element-Text bleibt heil."""
    if len(elem):
        if elem.text is not None and not elem.text.strip():
            elem.text = None
        for child in elem:
            _strip_xml_ws(child)
            if child.tail is not None and not child.tail.strip():
                child.tail = None


def _parse_xml(text: str):
    try:
        return ET.fromstring(text), None
    except ET.ParseError as e:
        line, col = e.position
        return None, FormatResult(False, "", str(e), line, col + 1)


def format_xml(text: str, indent: str = "  ") -> FormatResult:
    root, err = _parse_xml(text)
    if err:
        return err
    decl = _extract_xml_decl(text)
    _strip_xml_ws(root)
    ET.indent(root, space=indent)
    body = ET.tostring(root, encoding="unicode")
    out = (f"{decl}\n{body}\n" if decl else f"{body}\n")
    return FormatResult(True, out)


def minify_xml(text: str) -> FormatResult:
    root, err = _parse_xml(text)
    if err:
        return err
    decl = _extract_xml_decl(text)
    _strip_xml_ws(root)
    body = ET.tostring(root, encoding="unicode")
    return FormatResult(True, f"{decl}{body}" if decl else body)


def validate_xml(text: str) -> FormatResult:
    _root, err = _parse_xml(text)
    return err if err else FormatResult(True)
