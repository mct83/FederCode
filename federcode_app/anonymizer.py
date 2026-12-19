# -*- coding: utf-8 -*-
"""
anonymizer.py – E-Mail-/Datenschutz-Anonymisierer mit 1-Klick-Zurücktauschen (3.3.0).

Zweck:     Erkennt und ersetzt E-Mail-Adressen, IBANs, IPv4-/IPv6-Adressen sowie
           Personennamen (Anrede-Muster Herr/Frau/Dr./Prof. + frei konfigurierbare
           Namensliste) konsistent durch nummerierte Platzhalter ([EMAIL_1], [IBAN_1],
           [IP_1], [NAME_1] …). Speichert das Mapping pro Sitzung und stellt Originaldaten
           per 1-Klick-De-Anonymisierung wieder her.
Schnittstelle:
    PrivacyAnonymizer: .anonymize(text, custom_names=None, ...), .deanonymize(text),
                       .mapping, .clear()
    open_anonymizer_dialog(app) -> tk.Toplevel
Benutzt von: v33_wiring.py, tests/test_v33_features.py.
"""

import re
import tkinter as tk

from .i18n import tr
from .settings_tabs import style_btn

_EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
_IBAN_RE = re.compile(r"\b[A-Z]{2}\d{2}(?:[ ]?[A-Z0-9]{4}){3,7}(?:[ ]?[A-Z0-9]{1,4})?\b")
_IPV4_RE = re.compile(r"\b(?:(?:25[0-5]|2[0-4]\d|1?\d?\d)\.){3}(?:25[0-5]|2[0-4]\d|1?\d?\d)\b")
_IPV6_RE = re.compile(r"(?<![:\w])(?:(?:[0-9a-fA-F]{1,4}:){2,7}[0-9a-fA-F]{1,4}|(?:[0-9a-fA-F]{1,4}:){1,6}:[0-9a-fA-F]{0,4})(?![:\w])")
_SALUTATION_RE = re.compile(
    r"\b(?:Herr|Herrn|Frau|Dr\.|Prof\.|Prof\.\s+Dr\.)\s+"
    r"([A-ZÄÖÜ][a-zäöüß]+(?:\s+[A-ZÄÖÜ][a-zäöüß-]+)?)"
)


class PrivacyAnonymizer:
    """Sitzungsbezogener Anonymisierer mit umkehrbarem Platzhalter-Mapping."""

    def __init__(self):
        self._to_placeholder: dict[tuple[str, str], str] = {}
        self._to_original: dict[str, str] = {}
        self._counters: dict[str, int] = {}

    @property
    def mapping(self) -> dict[str, str]:
        return dict(self._to_original)

    def clear(self):
        self._to_placeholder.clear()
        self._to_original.clear()
        self._counters.clear()

    def _placeholder_for(self, kind: str, original: str) -> str:
        key = (kind, original)
        if key in self._to_placeholder:
            return self._to_placeholder[key]
        nxt = self._counters.get(kind, 0) + 1
        self._counters[kind] = nxt
        ph = f"[{kind}_{nxt}]"
        self._to_placeholder[key] = ph
        self._to_original[ph] = original
        return ph

    def anonymize(
        self,
        text: str,
        custom_names: list[str] | None = None,
        emails: bool = True,
        ibans: bool = True,
        ips: bool = True,
        names: bool = True,
    ) -> tuple[str, dict[str, int]]:
        """Ersetzt sensible Daten konsistent durch Platzhalter und zählt Treffer."""
        out = text or ""
        counts = {"EMAIL": 0, "IBAN": 0, "IP": 0, "NAME": 0}

        if emails:
            def _sub_email(m):
                counts["EMAIL"] += 1
                return self._placeholder_for("EMAIL", m.group(0))
            out = _EMAIL_RE.sub(_sub_email, out)

        if ibans:
            def _sub_iban(m):
                raw = m.group(0)
                compact = raw.replace(" ", "")
                if len(compact) < 15 or len(compact) > 34:
                    return raw
                counts["IBAN"] += 1
                return self._placeholder_for("IBAN", raw)
            out = _IBAN_RE.sub(_sub_iban, out)

        if ips:
            def _sub_ip(m):
                counts["IP"] += 1
                return self._placeholder_for("IP", m.group(0))
            out = _IPV4_RE.sub(_sub_ip, out)
            out = _IPV6_RE.sub(_sub_ip, out)

        if names:
            for nm in sorted({n.strip() for n in (custom_names or []) if n.strip()}, key=len, reverse=True):
                rx = re.compile(r"\b" + re.escape(nm) + r"\b")
                def _sub_custom(m):
                    counts["NAME"] += 1
                    return self._placeholder_for("NAME", m.group(0))
                out = rx.sub(_sub_custom, out)

            def _sub_sal(m):
                full = m.group(0)
                person = m.group(1)
                counts["NAME"] += 1
                ph = self._placeholder_for("NAME", person)
                return full[: m.start(1) - m.start(0)] + ph
            out = _SALUTATION_RE.sub(_sub_sal, out)

        return out, counts

    def deanonymize(self, text: str) -> tuple[str, int]:
        """Tauscht alle bekannten Platzhalter wieder gegen Originalwerte zurück."""
        out = text or ""
        replaced = 0
        for ph, orig in sorted(self._to_original.items(), key=lambda kv: len(kv[0]), reverse=True):
            n = out.count(ph)
            if n:
                out = out.replace(ph, orig)
                replaced += n
        return out, replaced


def open_anonymizer_dialog(app) -> tk.Toplevel:
    """Öffnet den Datenschutz-Anonymisierer-Dialog."""
    c = app.c
    anon = app.anonymizer
    win = tk.Toplevel(app.root)
    win.title(tr("Datenschutz-Anonymisierer"))
    win.configure(bg=c["panel_bg"])
    win.transient(app.root)
    win.geometry("580x430")
    win.minsize(480, 350)

    lbl_kw = {"bg": c["panel_bg"], "fg": c["panel_fg"]}
    chk_kw = {
        "bg": c["panel_bg"], "fg": c["panel_fg"],
        "activebackground": c["panel_bg"], "activeforeground": c["fg"],
        "selectcolor": c["bg"],
    }

    chk_f = tk.Frame(win, bg=c["panel_bg"], padx=12, pady=8)
    chk_f.pack(fill="x")
    v_em = tk.BooleanVar(value=True)
    v_ib = tk.BooleanVar(value=True)
    v_ip = tk.BooleanVar(value=True)
    v_nm = tk.BooleanVar(value=True)
    for txt, var in (
        (tr("E-Mail-Adressen"), v_em),
        (tr("IBANs"), v_ib),
        (tr("IP-Adressen"), v_ip),
        (tr("Personennamen"), v_nm),
    ):
        tk.Checkbutton(chk_f, text=txt, variable=var, **chk_kw).pack(side="left", padx=(0, 10))

    nm_f = tk.Frame(win, bg=c["panel_bg"], padx=12)
    nm_f.pack(fill="x", pady=(0, 6))
    tk.Label(nm_f, text=tr("Eigene Namen (kommagetrennt):"), **lbl_kw).pack(side="left")
    v_custom = tk.StringVar()
    tk.Entry(
        nm_f, textvariable=v_custom, bg=c["bg"], fg=c["fg"], insertbackground=c["cursor"],
        relief="flat", highlightthickness=1, highlightbackground=c["border"],
    ).pack(side="left", fill="x", expand=True, padx=(8, 0))

    v_info = tk.StringVar(value=tr("Gespeicherte Zuordnungen in dieser Sitzung: {n}", n=len(anon.mapping)))
    tk.Label(win, textvariable=v_info, anchor="w", **lbl_kw).pack(fill="x", padx=12, pady=(2, 4))

    box = tk.Text(
        win, height=10, bg=c["bg"], fg=c["fg"], relief="flat",
        highlightthickness=1, highlightbackground=c["border"], font=app.editor_font,
    )
    box.pack(fill="both", expand=True, padx=12, pady=(0, 8))

    def _refresh_map():
        box.configure(state="normal")
        box.delete("1.0", "end")
        if not anon.mapping:
            box.insert("1.0", tr("(noch keine Platzhalter gespeichert)"))
        else:
            for ph, orig in anon.mapping.items():
                box.insert("end", f"{ph}  ->  {orig}\n")
        box.configure(state="disabled")
        v_info.set(tr("Gespeicherte Zuordnungen in dieser Sitzung: {n}", n=len(anon.mapping)))

    def _do_mask():
        if app.read_only:
            return
        names_list = [x.strip() for x in v_custom.get().split(",") if x.strip()]
        src = app.text.get("1.0", "end-1c")
        masked, stats = anon.anonymize(
            src, custom_names=names_list,
            emails=v_em.get(), ibans=v_ib.get(), ips=v_ip.get(), names=v_nm.get(),
        )
        total = sum(stats.values())
        if total:
            app.text.edit_separator()
            app.text.delete("1.0", "end")
            app.text.insert("1.0", masked)
            app.text.edit_separator()
        _refresh_map()
        app.statusbar.show_message(tr("{n} sensible Stellen anonymisiert", n=total))

    def _do_unmask():
        if app.read_only:
            return
        src = app.text.get("1.0", "end-1c")
        restored, count = anon.deanonymize(src)
        if count:
            app.text.edit_separator()
            app.text.delete("1.0", "end")
            app.text.insert("1.0", restored)
            app.text.edit_separator()
        app.statusbar.show_message(tr("{n} Platzhalter zurückgetauscht", n=count))

    def _do_clear():
        anon.clear()
        _refresh_map()

    bar = tk.Frame(win, bg=c["panel_bg"], padx=12, pady=8)
    bar.pack(fill="x")
    for txt, fn in (
        (tr("Anonymisieren"), _do_mask),
        (tr("Zurücktauschen"), _do_unmask),
        (tr("Zuordnung leeren"), _do_clear),
    ):
        b = tk.Button(bar, text=txt, command=fn)
        style_btn(b, c)
        b.pack(side="left", padx=(0, 6))
    b_cl = tk.Button(bar, text=tr("Schließen"), command=win.destroy)
    style_btn(b_cl, c)
    b_cl.pack(side="right")

    _refresh_map()
    win.bind("<Escape>", lambda e: win.destroy())
    return win
