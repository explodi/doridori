# Dindon

> I was drawn for road signs and railway stations,
> for words read at speed from a passing window.
> Then I was painted over a prison gate on a mountain,
> and the mountain began to speak other languages.
> Some of them asked for letters I had never carried.
> So I left my name at the gate, and walked on as *Dindon*.

**Dindon** is [D-DIN](https://www.datto.com/fonts/d-din), Datto's open
revival of the German road-sign lettering DIN 1451, drawn by Charles Nix at
Monotype. D-DIN, D-DIN Condensed and D-DIN Expanded are Reserved Font Names,
so a version that learns new letters needs a name of its own. *Dindon* keeps
the DIN, and is French for a turkey: the bird it borrowed its name from is on
its way to Turkish and Polish.

It is the lettering of the jail sign in *Escape from Montegrande*.

## What it is

Version 1.000 is D-DIN, glyph for glyph, under the new names. The letters
Polish and Turkish need and D-DIN lacks (ą ć ę ł ń ś ź ż, ğ ş, Ğ İ Ş and
their capitals) come next, drawn from D-DIN's own shapes.

| Family | Styles | From |
| --- | --- | --- |
| Dindon | Regular, Bold, Italic | D-DIN |
| Dindon Condensed | Regular, Bold | D-DIN Condensed |
| Dindon Expanded | Regular, Bold, Italic | D-DIN Expanded |

## Use

`fonts/` has every style as TTF (apps and games) and WOFF2 (the web):

```css
@font-face { font-family: "Dindon"; font-weight: 700; src: url("Dindon-Bold.woff2") format("woff2"); }
```

To build them again from the unmodified D-DIN files in `upstream/`:

```sh
pip install fonttools brotli
python3 build.py
```

## License

Dindon is licensed under the [SIL Open Font License, Version 1.1](OFL.txt)
(FAQ: <https://openfontlicense.org>). You can use it in games and other
software, bundle it, and change it; a changed version needs a name other than
Dindon or D-DIN. `upstream/` keeps Datto's files and their own licence and
FONTLOG, as the OFL asks.
