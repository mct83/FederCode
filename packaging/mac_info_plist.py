# -*- coding: utf-8 -*-
"""
mac_info_plist.py – Inhalt der Info.plist für FederCode.app (macOS).

Wird von FederCode_mac.spec benutzt (PyInstaller schreibt daraus Contents/Info.plist).
Die Dokumenttypen sorgen dafür, dass FederCode im Finder unter
„Öffnen mit“ für Textdateien auftaucht (Rolle „Editor“, Rang „Alternate“ =
FederCode wird angeboten, aber nicht ungefragt zum Standardprogramm).
Schnittstelle:
    info_plist(version) -> dict        (Test: tests/test_packaging.py)
    DOC_EXTENSIONS, DOC_UTIS
"""

DOC_UTIS = [
    "public.plain-text", "public.text", "public.source-code", "public.script",
    "public.shell-script", "public.python-script", "public.html", "public.xml",
    "public.json", "public.comma-separated-values-text", "public.log",
    "net.daringfireball.markdown", "public.css", "com.netscape.javascript-source",
]

DOC_EXTENSIONS = [
    "txt", "md", "markdown", "html", "htm", "xml", "svg", "log", "rst", "json", "csv",
    "tsv", "yaml", "yml", "toml", "ini", "cfg", "conf", "reg", "py", "js", "ts", "css",
    "c", "cpp", "h", "cs", "java", "php", "sql", "ps1", "bat", "cmd", "sh",
]


def info_plist(version: str) -> dict:
    return {
        "CFBundleName": "FederCode",
        "CFBundleDisplayName": "FederCode",
        "CFBundleShortVersionString": version,
        "CFBundleVersion": version,
        "CFBundleDevelopmentRegion": "de",
        "NSHumanReadableCopyright": "© 2026 Sebastian Teschner",
        "NSHighResolutionCapable": True,          # scharfe Schrift auf Retina-Bildschirmen
        "LSMinimumSystemVersion": "10.13",
        "LSApplicationCategoryType": "public.app-category.developer-tools",
        "CFBundleDocumentTypes": [
            {"CFBundleTypeName": "Text- und Code-Dateien", "CFBundleTypeRole": "Editor",
             "LSHandlerRank": "Alternate", "LSItemContentTypes": DOC_UTIS},
            {"CFBundleTypeName": "Weitere Textformate", "CFBundleTypeRole": "Editor",
             "LSHandlerRank": "Alternate", "CFBundleTypeExtensions": DOC_EXTENSIONS},
        ],
    }
