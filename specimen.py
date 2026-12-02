#!/usr/bin/env python3
"""Render specimen.png from the built fonts (fonts/): python3 specimen.py

A road sign in Polish, Turkish, Russian and Ukrainian, then every letter
build.py adds, in each family. Needs Pillow: pip install pillow
"""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
FONTS = HERE / "fonts"
W, H = 1600, 1120
GREEN, WHITE, PAPER, INK, GREY = (0, 98, 65), (255, 255, 255), (244, 242, 236), (24, 24, 24), (120, 120, 116)
ADDED = "Ą Ć Ę Ł Ń Ś Ź Ż Ğ İ Ş  ą ć ę ł ń ś ź ż ğ ş   А В Г З И К М Н О Р Т У Ц Ь Ю Я"


def font(stem, size):
    return ImageFont.truetype(str(FONTS / f"{stem}.ttf"), size)


def main():
    image = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(image)

    # The sign: white lettering and border on green, as DIN 1451 is used.
    sign = (60, 50, W - 60, 690)
    draw.rounded_rectangle(sign, radius=28, fill=GREEN)
    draw.rounded_rectangle((sign[0] + 14, sign[1] + 14, sign[2] - 14, sign[3] - 14), radius=18, outline=WHITE, width=8)
    rows = [("ŁÓDŹ  ·  GDAŃSK  ·  ŚWINOUJŚCIE", 88), ("İZMİR  ·  ÇANAKKALE  ·  MUĞLA", 88),
            ("ТЮРЬМА ОКРУГА MONTEGRANDE", 80), ("В'ЯЗНИЦЯ ОКРУГУ MONTEGRANDE", 80),
            ("Zażółć gęślą jaźń. Pijamalı hasta yağız şoföre çabucak güvendi.", 34)]
    y = sign[1] + 62
    for text, size in rows:
        draw.text((sign[0] + 70, y), text, font=font("Doridori-Bold", size), fill=WHITE)
        y += size + 36

    # Every letter added, in each family and style.
    y = 740
    for stem in ("Doridori-Regular", "Doridori-Bold", "Doridori-Italic", "DoridoriCondensed-Bold", "DoridoriExpanded-Regular"):
        draw.text((70, y), ADDED, font=font(stem, 36), fill=INK)
        draw.text((W - 70, y + 40), stem, font=font("Doridori-Regular", 20), fill=GREY, anchor="rs")
        y += 70

    image.save(HERE / "specimen.png", optimize=True)
    print("specimen.png")


if __name__ == "__main__":
    main()
