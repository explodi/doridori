#!/usr/bin/env python3
"""Build Doridori from the unmodified D-DIN files in upstream/.

Doridori is D-DIN (Datto Inc., design Charles Nix, SIL OFL 1.1) under a name of
its own: D-DIN, D-DIN Condensed and D-DIN Expanded are Reserved Font Names,
so a version with added glyphs cannot carry them. Every glyph, metric and
feature is D-DIN's; build.py renames each style and writes it to fonts/.

  D-DIN            -> Doridori            (Regular, Bold, Italic)
  D-DIN Condensed  -> Doridori Condensed  (Regular, Bold)
  D-DIN Expanded   -> Doridori Expanded   (Regular, Bold, Italic)

  python3 build.py            fonts/Doridori*.{ttf,woff2}

Needs fontTools (and brotli for WOFF2): pip install fonttools brotli
"""

from pathlib import Path

from fontTools.ttLib import TTFont

HERE = Path(__file__).resolve().parent
UPSTREAM = HERE / "upstream"
FONTS = HERE / "fonts"
VERSION = "1.000"
COPYRIGHT = "Copyright (c) 2017, Datto Inc. Copyright (c) 2026, explodi."

# upstream file -> (family, style); the family is what replaces each Reserved Font Name.
STYLES = {
    "D-DIN.ttf": ("Doridori", "Regular"),
    "D-DIN-Bold.ttf": ("Doridori", "Bold"),
    "D-DIN-Italic.ttf": ("Doridori", "Italic"),
    "D-DINCondensed.ttf": ("Doridori Condensed", "Regular"),
    "D-DINCondensed-Bold.ttf": ("Doridori Condensed", "Bold"),
    "D-DINExp.ttf": ("Doridori Expanded", "Regular"),
    "D-DINExp-Bold.ttf": ("Doridori Expanded", "Bold"),
    "D-DINExp-Italic.ttf": ("Doridori Expanded", "Italic"),
}


def rename(font: TTFont, family: str, style: str) -> None:
    postscript = f"{family.replace(' ', '')}-{style}"
    full = family if style == "Regular" else f"{family} {style}"
    # Regular, Bold and Italic are the four-style model's own names; others would need IDs 16/17.
    names = {
        0: COPYRIGHT,
        1: family,
        2: style,
        3: f"{VERSION};explodi;{postscript}",
        4: full,
        5: f"Version {VERSION}",
        6: postscript,
        7: "",
        11: "https://github.com/explodi/doridori",
        13: "This Font Software is licensed under the SIL Open Font License, Version 1.1.",
        14: "https://openfontlicense.org",
    }
    table = font["name"]
    table.names = [record for record in table.names if record.nameID not in names and record.nameID not in (16, 17)]
    for name_id, text in names.items():
        if text:
            table.setName(text, name_id, 3, 1, 0x409)
            table.setName(text, name_id, 1, 0, 0)
    font["head"].fontRevision = float(VERSION)
    leftover = [record.toUnicode() for record in table.names if "D-DIN" in record.toUnicode()]
    if leftover:
        raise SystemExit(f"{postscript}: a Reserved Font Name is left in the name table: {leftover}")


def main() -> None:
    FONTS.mkdir(exist_ok=True)
    for source, (family, style) in STYLES.items():
        font = TTFont(UPSTREAM / source)
        rename(font, family, style)
        stem = f"{family.replace(' ', '')}-{style}"
        font.save(FONTS / f"{stem}.ttf")
        font.flavor = "woff2"
        font.save(FONTS / f"{stem}.woff2")
        print(f"fonts/{stem}.ttf")


if __name__ == "__main__":
    main()
