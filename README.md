# Doridori

> I was drawn for road signs and railway stations,
> for words read at speed from a passing window.
> Then I was painted over a prison gate on a mountain,
> and the mountain began to speak other languages.
> Some of them asked for letters I had never carried.
> So I left my name at the gate, and walked on as *Doridori*.

**Doridori** is [D-DIN](https://www.datto.com/fonts/d-din), Datto's open
revival of the German road-sign lettering DIN 1451, drawn by Charles Nix at
Monotype. D-DIN, D-DIN Condensed and D-DIN Expanded are Reserved Font Names,
so a version that learns new letters needs a name of its own: *Doridori*.

It is the lettering of the jail sign in *Escape from Montegrande*.

![ŁÓDŹ · GDAŃSK · ŚWINOUJŚCIE / İZMİR · ÇANAKKALE · MUĞLA / ТЮРЬМА ОКРУГА MONTEGRANDE / В'ЯЗНИЦЯ ОКРУГУ MONTEGRANDE](specimen.png)

## What it is

Doridori is D-DIN, glyph for glyph, under the new names, plus the letters
Polish and Turkish need and D-DIN lacks, in every style. Version 1.000 was
the renamed D-DIN alone; version 1.100 adds Ą ą Ć ć Ę ę Ł ł Ń ń Ś ś Ź ź Ż ż
and Ğ ğ İ Ş ş (D-DIN already had Ó ó, Ç ç, Ö ö, Ü ü and ı). Version 1.200
adds the sixteen Cyrillic capitals the Russian and Ukrainian jail signs
spell, А В Г З И К М Н О Р Т У Ц Ь Ю Я: a start on Cyrillic, not yet the
alphabet.

| Family | Styles | From |
| --- | --- | --- |
| Doridori | Regular, Bold, Italic | D-DIN |
| Doridori Condensed | Regular, Bold | D-DIN Condensed |
| Doridori Expanded | Regular, Bold, Italic | D-DIN Expanded |

## What was added, and how

Every glyph D-DIN has is untouched. Each new Latin letter is a composite of
the style's own letter and a mark, so it is drawn and hinted exactly as
D-DIN draws its base; `build.py` measures each style and places the marks
itself.

| Added | Mark | From |
| --- | --- | --- |
| Ć ć Ń ń Ś ś Ź ź | acute | D-DIN's own acute, the one in É and é |
| Ż ż İ | dot above (U+0307) | D-DIN's own dot accent ˙, the dot of i |
| Ş ş | cedilla | D-DIN's own cedilla ¸, under S's and s's foot as Ç's and ç's is under C's and c's |
| Ğ ğ | breve ˘ (U+02D8, U+0306) | drawn for D-DIN: a half ring 1.25 times as wide as its ring ˚, with the ring's stroke |
| Ą ą Ę ę | ogonek ˛ (U+02DB, U+0328) | drawn for D-DIN: a straight stroke from the right of the letter's foot down to the left, turning round a circle into a tail, with the ring's stroke and as deep as the cedilla |
| Ł ł | bar | drawn for D-DIN: a bar as thick as the hyphen, rising at 28° across the stem |

Marks above are centred where D-DIN centres its own acute and dieresis over
its accented letters, at its own heights (capitals' as high as it raises
Ü's dieresis over ü's); in the italics they follow the slant. The new
letters kern as their base letters do, and the fonts declare the Latin 2 and
Turkish code pages.

The Cyrillic capitals are D-DIN's own letters and strokes, measured in each
style; in the italics they are turned and mirrored upright, then slanted
again, so they lean as the rest do.

| Added | From |
| --- | --- |
| А В К М Н О Р Т | D-DIN's A B K M H O P T, as components |
| З | D-DIN's three, as a component |
| Г Ь | D-DIN's L and P, turned over |
| И Я | D-DIN's N and R, mirrored |
| У | Y's two arms, measured: the right one runs on, as wide, down to the baseline, the left one ends inside it |
| Ц | H's stems on E's foot bar, which reaches 0.45 of a stem past the right stem, where a tail 0.85 of a stem wide hangs as deep as Q's tail |
| Ю | H's left stem and crossbar, the crossbar showing 0.6 of a stem before D-DIN's O |

Г kerns as F, И as N and У as Y; the others as their Latin twins.

## Use

`fonts/` has every style as TTF (apps and games) and WOFF2 (the web):

```css
@font-face { font-family: "Doridori"; font-weight: 700; src: url("Doridori-Bold.woff2") format("woff2"); }
```

To build them again from the unmodified D-DIN files in `upstream/`:

```sh
pip install fonttools skia-pathops brotli pillow
python3 build.py       # fonts/Doridori*.{ttf,woff2}
python3 specimen.py    # specimen.png, from the built fonts
```

A build of the same sources gives the same bytes.

## License

Doridori is licensed under the [SIL Open Font License, Version 1.1](OFL.txt)
(FAQ: <https://openfontlicense.org>). You can use it in games and other
software, bundle it, and change it; a changed version needs a name other than
Doridori or D-DIN. `upstream/` keeps Datto's files and their own licence and
FONTLOG, as the OFL asks.
