# -*- coding: utf-8 -*-
"""
make_icon.py – erzeugt das FederCode-Symbol (einfaches Editor-Fenster).

    python make_icon.py            -> icon.ico (Windows) und icon.png (1024 px, für macOS)
    python make_icon.py --nur-png  -> nur icon.png
Braucht Pillow (pip install pillow) – nur dieses Hilfsskript, nicht der Editor.
Aus icon.png baut packaging/make_icns.sh auf dem Mac die Datei FederCode.icns.
"""
import sys

from PIL import Image, ImageDraw


def draw(size: int) -> Image.Image:
    f = size / 256  # alle Maße sind für 256 px angegeben und werden skaliert
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    # Abgerundete, dunkle Grundform (Editor-Fenster)
    d.rounded_rectangle([8 * f, 8 * f, size - 8 * f, size - 8 * f], radius=48 * f,
                        fill=(30, 30, 30, 255), outline=(14, 99, 156, 255), width=round(10 * f))
    # Drei „Textzeilen“ in Akzentblau
    for x, y, breite in ((72, 92, 112), (72, 126, 78), (72, 160, 138)):
        d.rounded_rectangle([x * f, y * f, (x + breite) * f, (y + 14) * f], radius=7 * f,
                            fill=(90, 160, 210, 255))
    # Weißer Cursor-Strich am Ende der letzten Zeile
    x_ende = 72 + 138 + 12
    d.rectangle([x_ende * f, 154 * f, (x_ende + 8) * f, 180 * f], fill=(255, 255, 255, 255))
    return img


if __name__ == "__main__":
    draw(1024).save("icon.png")
    print("icon.png erstellt (1024 x 1024)")
    if "--nur-png" not in sys.argv:
        draw(256).save("icon.ico", sizes=[(16, 16), (24, 24), (32, 32), (48, 48),
                                          (64, 64), (128, 128), (256, 256)])
        print("icon.ico erstellt")
