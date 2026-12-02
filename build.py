#!/usr/bin/env python3
"""Build Doridori from the unmodified D-DIN files in upstream/.

Doridori is D-DIN (Datto Inc., design Charles Nix, SIL OFL 1.1) under a name of
its own: D-DIN, D-DIN Condensed and D-DIN Expanded are Reserved Font Names,
so a version with added glyphs cannot carry them. build.py renames each style,
adds the letters Polish and Turkish need and D-DIN lacks, and writes it to
fonts/.

  D-DIN            -> Doridori            (Regular, Bold, Italic)
  D-DIN Condensed  -> Doridori Condensed  (Regular, Bold)
  D-DIN Expanded   -> Doridori Expanded   (Regular, Bold, Italic)

Every style gains, from its own outlines and marks:

  Ć ć Ń ń Ś ś Ź ź   the letter with D-DIN's own acute (that of É and é)
  Ż ż İ             the letter with D-DIN's own dot accent ˙ (the dot of i)
  Ş ş               the letter with D-DIN's own cedilla ¸ (that of Ç and ç),
                    under its foot as ç's is under c's
  Ğ ğ               the letter with a breve ˘ drawn for D-DIN: a half ring,
                    1.25 times as wide as its ring ˚, with the ring's stroke
  Ą ą Ę ę           the letter with an ogonek ˛ drawn for D-DIN: a hook of
                    a straight stroke and a circular arc, with the ring's
                    stroke, as deep as the cedilla, from the right
                    end of the letter's foot
  Ł ł               the letter with a slanted bar, as thick as the hyphen,
                    across its stem

and the Cyrillic capitals of the Russian and Ukrainian jail signs of Escape
from Montegrande (ТЮРЬМА ОКРУГА, В'ЯЗНИЦЯ ОКРУГУ), no more:

  А В К М Н О Р Т   the Latin A B K M H O P T themselves
  З                 D-DIN's own three
  Г Ь               L and P turned over
  И Я               N and R mirrored
  У                 Y's two arms, the right one run on down to the baseline
  Ц                 H's stems on E's foot bar, with a tail as deep as Q's
  Ю                 H's left stem and its crossbar, joined to O

Marks above sit where D-DIN sets its own: centred where its accented letters
centre the acute and the dieresis, at its own heights (capitals as high as
it raises Ü's dieresis over ü's); in the italics everything follows the
slant. The new letters kern as their base letters do. Every glyph D-DIN has
is left as it is.

  python3 build.py            fonts/Doridori*.{ttf,woff2}
  python3 specimen.py         specimen.png, from the built fonts

Needs fontTools, skia-pathops (to merge a drawn letter's strokes) and brotli
(for WOFF2): pip install fonttools skia-pathops brotli
"""

import math
from copy import deepcopy
from pathlib import Path

import pathops
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont
from fontTools.ttLib.tables._g_l_y_f import Glyph, GlyphComponent

HERE = Path(__file__).resolve().parent
UPSTREAM = HERE / "upstream"
FONTS = HERE / "fonts"
VERSION = "1.200"
COPYRIGHT = "Copyright (c) 2017, Datto Inc. Copyright (c) 2026, explodi."
# 2026-12-02 00:00 UTC, in seconds since 1904 (the 'head' table's epoch), so a
# build of the same sources gives the same bytes.
RELEASED = 3879014400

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

# The new marks: name -> Unicode. The combining ones have no advance, the
# spacing ones D-DIN's mark advance.
COMBINING = {"uni0306": 0x0306, "uni0307": 0x0307, "uni0328": 0x0328}
SPACING = {"breve": 0x02D8, "ogonek": 0x02DB}
# The new letters: (name, Unicode, base letter, mark).
LETTERS = [
    ("Aogonek", 0x0104, "A", "ogonek"), ("aogonek", 0x0105, "a", "ogonek"),
    ("Cacute", 0x0106, "C", "acute"), ("cacute", 0x0107, "c", "acute"),
    ("Eogonek", 0x0118, "E", "ogonek"), ("eogonek", 0x0119, "e", "ogonek"),
    ("Gbreve", 0x011E, "G", "breve"), ("gbreve", 0x011F, "g", "breve"),
    ("Idotaccent", 0x0130, "I", "dot"),
    ("Lslash", 0x0141, "L", "stroke"), ("lslash", 0x0142, "l", "stroke"),
    ("Nacute", 0x0143, "N", "acute"), ("nacute", 0x0144, "n", "acute"),
    ("Sacute", 0x015A, "S", "acute"), ("sacute", 0x015B, "s", "acute"),
    ("Scedilla", 0x015E, "S", "cedilla"), ("scedilla", 0x015F, "s", "cedilla"),
    ("Zacute", 0x0179, "Z", "acute"), ("zacute", 0x017A, "z", "acute"),
    ("Zdotaccent", 0x017B, "Z", "dot"), ("zdotaccent", 0x017C, "z", "dot"),
]
# Where D-DIN centres its marks above: its accented letters, by the mark
# they carry and the letter under it.
MODELS = ["A", "E", "I", "O", "U", "a", "e", "o", "u"]
# The breve against D-DIN's ring: as wide as 1.25 rings, 0.62 of one deep.
BREVE_WIDTH, BREVE_DEPTH = 1.25, 0.62
# The ogonek: a stroke 1.2 of its thickness long, from the letter's foot
# down to the left, then a circle from 150° round the bottom to 320° (its
# tail, pointing up to the right).
OGONEK_STRAIGHT, OGONEK_FROM, OGONEK_TO = 1.2, 150.0, 320.0
# The Ł bar: rising at 28°, reaching past the stem by 0.75 of the stem on
# each side, centred 0.42 of the capital's height up (0.52 of l's x-height).
STROKE_ANGLE, STROKE_REACH = 28.0, 0.75
STROKE_HEIGHT = {"L": ("cap", 0.42), "l": ("x", 0.52)}
# The Cyrillic capitals the jail signs use. Those Cyrillic shares with Latin:
# (name, Unicode, Latin letter), drawn as that letter.
CYRILLIC_AS_LATIN = [
    ("uni0410", 0x0410, "A"), ("uni0412", 0x0412, "B"), ("uni041A", 0x041A, "K"), ("uni041C", 0x041C, "M"),
    ("uni041D", 0x041D, "H"), ("uni041E", 0x041E, "O"), ("uni0420", 0x0420, "P"), ("uni0422", 0x0422, "T"),
]
# The others: (name, Unicode, the Latin letter they kern as, or None).
CYRILLIC_DRAWN = [
    ("uni0413", 0x0413, "F"),   # Г
    ("uni0417", 0x0417, None),  # З
    ("uni0418", 0x0418, "N"),   # И
    ("uni0423", 0x0423, "Y"),   # У
    ("uni0426", 0x0426, None),  # Ц
    ("uni042C", 0x042C, None),  # Ь
    ("uni042E", 0x042E, None),  # Ю
    ("uni042F", 0x042F, None),  # Я
]
# Ц's foot bar reaches past its right stem by this share of the stem, where
# its tail hangs; the tail is this share of a stem wide; the letter keeps this
# share of H's right side bearing.
TSE_REACH, TSE_TAIL, TSE_SIDE = 0.45, 0.85, 0.4
# Ю: the crossbar shows this share of a stem between the stem and the O.
YU_BAR = 0.6
# A component placed by its offset, rounded to the grid as D-DIN's are.
ROUND_XY_TO_GRID, USE_MY_METRICS = 0x0004, 0x0200


class Style:
    """One D-DIN style: its outlines, measured."""

    def __init__(self, font: TTFont):
        self.font = font
        self.glyf = font["glyf"]
        self.slope = math.tan(math.radians(-font["post"].italicAngle))
        self.cap = font["OS/2"].sCapHeight
        self.x_height = font["OS/2"].sxHeight

    def bounds(self, name):
        pen = BoundsPen(self.font.getGlyphSet())
        self.font.getGlyphSet()[name].draw(pen)
        return pen.bounds

    def points(self, name):
        coordinates, _, _ = self.glyf[name].getCoordinates(self.glyf)
        return list(coordinates)

    def centre(self, name):
        x0, y0, x1, y1 = self.bounds(name)
        return (x0 + x1) / 2, (y0 + y1) / 2

    def axis(self, name, y):
        """The letter's middle at height y: its box's centre, moved along the slant."""
        cx, cy = self.centre(name)
        return cx + self.slope * (y - cy)

    def foot(self, name):
        """The middle of the letter's lowest points."""
        points = self.points(name)
        bottom = min(y for _, y in points)
        xs = [x for x, y in points if y <= bottom + 1]
        return (min(xs) + max(xs)) / 2, bottom

    def spans(self, name, y):
        """Where the letter has ink along the line at height y, left to right."""
        pen = DecomposingRecordingPen(self.font.getGlyphSet())
        self.font.getGlyphSet()[name].draw(pen)
        crossings, start, current = [], None, None
        for op, args in pen.value:
            if op == "moveTo":
                start = current = args[0]
                continue
            if op == "closePath" or op == "endPath":
                segments = [(current, start)] if current != start else []
            elif op == "lineTo":
                segments = [(current, args[0])]
            else:  # qCurveTo: flatten each quadratic piece
                segments, p0 = [], current
                for p1, p2 in implied(current, args):
                    for k in range(1, 17):
                        t = k / 16
                        point = ((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0],
                                 (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1])
                        segments.append((p0, point))
                        p0 = point
                    p0 = p2
            for (x0, y0), (x1, y1) in segments:
                if (y0 <= y < y1) or (y1 <= y < y0):
                    crossings.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            if op not in ("closePath", "endPath"):
                current = args[-1]
        crossings.sort()
        return list(zip(crossings[0::2], crossings[1::2]))


def implied(start, args):
    """A TrueType qCurveTo's off-curve points as (control, end) pairs."""
    *controls, end = args
    pairs = []
    for i, control in enumerate(controls):
        nxt = controls[i + 1] if i + 1 < len(controls) else end
        mid = nxt if i + 1 == len(controls) else ((control[0] + nxt[0]) / 2, (control[1] + nxt[1]) / 2)
        pairs.append((control, mid))
    return pairs


def arc(cx, cy, rx, ry, start, end):
    """Quadratic pieces along an ellipse from `start` to `end` degrees, at
    most 30° each: (on, off) points ending on the end point, the start point first."""
    steps = max(1, math.ceil(abs(end - start) / 30))
    step = math.radians(end - start) / steps
    a = math.radians(start)
    points = [("on", cx + rx * math.cos(a), cy + ry * math.sin(a))]
    for k in range(steps):
        a0 = math.radians(start) + k * step
        mid, reach = a0 + step / 2, 1 / math.cos(step / 2)
        points.append(("off", cx + rx * reach * math.cos(mid), cy + ry * reach * math.sin(mid)))
        points.append(("on", cx + rx * math.cos(a0 + step), cy + ry * math.sin(a0 + step)))
    return points


def draw_contour(pen, points, slope):
    """Draws (kind, x, y) points as one closed contour, slanted by `slope`."""
    lean = lambda x, y: (round(x + slope * y), round(y))
    pen.moveTo(lean(*points[0][1:]))
    pending = []
    for kind, x, y in points[1:]:
        if kind == "off":
            pending.append(lean(x, y))
            continue
        if pending:
            pen.qCurveTo(*pending, lean(x, y))
            pending = []
        else:
            pen.lineTo(lean(x, y))
    pen.closePath()


def clockwise(points):
    """TrueType fills to the right of a contour: outer contours run clockwise."""
    area = sum(x0 * y1 - x1 * y0 for (_, x0, y0), (_, x1, y1) in zip(points, points[1:] + points[:1]))
    return points if area < 0 else points[::-1]


def ring_stroke(style):
    """The ring's width, depth and stroke: its outer box less its counter's."""
    contours = contours_of(style, "ring")
    boxes = sorted((box(c) for c in contours), key=lambda b: (b[2] - b[0]), reverse=True)
    outer, inner = boxes[0], boxes[1]
    stroke = ((inner[0] - outer[0]) + (outer[2] - inner[2]) + (inner[1] - outer[1]) + (outer[3] - inner[3])) / 4
    return outer[2] - outer[0], outer[3] - outer[1], stroke


def contours_of(style, name):
    coordinates, ends, _ = style.glyf[name].getCoordinates(style.glyf)
    starts = [0] + [end + 1 for end in ends[:-1]]
    return [list(coordinates[s:e + 1]) for s, e in zip(starts, ends)]


def box(points):
    xs, ys = [x for x, _ in points], [y for _, y in points]
    return min(xs), min(ys), max(xs), max(ys)


def new_glyph(font, name, glyph, advance, unicode=None, gdef_class=1):
    order = font.getGlyphOrder()
    if name in order:
        raise SystemExit(f"{name} is already in the font")
    font.setGlyphOrder(order + [name])
    font["glyf"].glyphs[name] = glyph
    font["glyf"].glyphOrder = font.getGlyphOrder()
    glyph.recalcBounds(font["glyf"])
    font["hmtx"][name] = (advance, getattr(glyph, "xMin", 0))
    if unicode is not None:
        for table in font["cmap"].tables:
            if table.isUnicode():
                table.cmap[unicode] = name
    font["GDEF"].table.GlyphClassDef.classDefs[name] = gdef_class


def composite(parts, metrics=True):
    glyph = Glyph()
    glyph.numberOfContours = -1
    glyph.components = []
    for i, (name, x, y) in enumerate(parts):
        component = GlyphComponent()
        component.glyphName, component.x, component.y = name, round(x), round(y)
        component.flags = ROUND_XY_TO_GRID | (USE_MY_METRICS if i == 0 and metrics else 0)
        glyph.components.append(component)
    return glyph


def drawn(draw):
    pen = TTGlyphPen(None)
    draw(pen)
    return pen.glyph()


def median(values):
    values = sorted(values)
    return values[len(values) // 2]


def mark_offsets(style):
    """How far right of a letter's slanted middle D-DIN centres each of its
    marks above (the median over its accented letters: the acute leans, so
    it sits right of the middle), and how high it raises capitals' marks."""
    offsets, raises = {"acutecomb": [], "uni0308": []}, []
    for model in MODELS:
        for mark, suffix in (("acutecomb", "acute"), ("uni0308", "dieresis")):
            component = next(c for c in style.glyf[model + suffix].components if c.glyphName == mark)
            mx, my = style.centre(mark)
            offsets[mark].append(mx + component.x - style.axis(model, my + component.y))
            if model.isupper() and mark == "uni0308":
                raises.append(component.y)
    return {mark: median(values) for mark, values in offsets.items()}, median(raises)


def add_marks(style):
    """The breve, dot and ogonek as combining marks (centred on 0) and the
    breve and ogonek also as spacing ones."""
    font, slope = style.font, style.slope
    advance = font["hmtx"]["dotaccent"][0]

    ring_width, ring_depth, stroke = ring_stroke(style)
    # The breve's middle at the dieresis's.
    middle = style.centre("uni0308")[1]
    outer_x, outer_y = ring_width * BREVE_WIDTH / 2, ring_depth * BREVE_DEPTH
    top = middle + outer_y / 2

    def breve(pen):
        points = arc(0, top, outer_x, outer_y, 180, 360) + list(reversed(arc(0, top, outer_x - stroke, outer_y - stroke, 180, 360)))
        # Leaned about the mark's own middle, as D-DIN's italic marks are.
        pen_points = [(k, x - slope * middle, y) for k, x, y in clockwise(points)]
        draw_contour(pen, pen_points, slope)

    dot_x, _ = style.centre("dotaccent")
    # The dot is D-DIN's own glyph: a component, moved to centre on 0.
    dot_glyph = composite([("dotaccent", -round(dot_x), 0)], metrics=False)

    # The hook: a straight stroke from the letter's foot down to the left,
    # turning round a circle into a tail to the right, as deep as the
    # cedilla. Its centre line's top end is the origin, half a stroke above
    # the baseline, inside the foot.
    ogonek_stroke = stroke
    _, cedilla_bottom, _, _ = style.bounds("cedilla")
    turn = math.radians(OGONEK_FROM)
    way_in = (math.sin(turn), -math.cos(turn))  # back up the stroke, into the foot
    straight = ogonek_stroke * OGONEK_STRAIGHT
    foot = ogonek_stroke / 2
    radius = (-cedilla_bottom + foot - straight * way_in[1] - ogonek_stroke / 2) / (1 + math.sin(turn))
    centre = (-straight * way_in[0] - radius * math.cos(turn), foot - straight * way_in[1] - radius * math.sin(turn))

    def ogonek(pen):
        outer = arc(*centre, radius + ogonek_stroke / 2, radius + ogonek_stroke / 2, OGONEK_FROM, OGONEK_TO)
        inner = arc(*centre, radius - ogonek_stroke / 2, radius - ogonek_stroke / 2, OGONEK_FROM, OGONEK_TO)
        into_foot = lambda point: ("on", point[1] + straight * way_in[0], point[2] + straight * way_in[1])
        contour = [into_foot(outer[0])] + outer + list(reversed(inner)) + [into_foot(inner[0])]
        draw_contour(pen, clockwise(contour), slope)

    new_glyph(font, "uni0306", drawn(breve), 0, COMBINING["uni0306"], 3)
    new_glyph(font, "uni0307", dot_glyph, 0, COMBINING["uni0307"], 3)
    new_glyph(font, "uni0328", drawn(ogonek), 0, COMBINING["uni0328"], 3)
    new_glyph(font, "breve", composite([("uni0306", advance / 2, 0)], metrics=False), advance, SPACING["breve"])
    new_glyph(font, "ogonek", composite([("uni0328", advance / 2, 0)], metrics=False), advance, SPACING["ogonek"])
    return ogonek_stroke


def add_stroke_bar(style):
    """The Ł bar, centred on 0: a parallelogram as thick as the hyphen
    (measured upright), rising at STROKE_ANGLE, as long as the stem plus
    STROKE_REACH of it on each side."""
    _, hyphen_bottom, _, hyphen_top = style.bounds("hyphen")
    thickness = hyphen_top - hyphen_bottom
    stem = min(right - left for left, right in style.spans("l", style.x_height / 2))
    half = stem * (0.5 + STROKE_REACH)
    rise = half * math.tan(math.radians(STROKE_ANGLE))
    corners = [("on", -half, -rise - thickness / 2), ("on", -half, -rise + thickness / 2),
               ("on", half, rise + thickness / 2), ("on", half, rise - thickness / 2)]

    def bar(pen):
        draw_contour(pen, clockwise(corners), 0)  # placed on the slanted stem, not leaned itself

    new_glyph(style.font, "lslash.bar", drawn(bar), 0, None, 3)
    return half


def add_letters(style, ogonek_stroke, bar_half):
    font = style.font
    offsets, cap_raise = mark_offsets(style)
    marks = {"acute": "acutecomb", "dot": "uni0307", "breve": "uni0306", "ogonek": "uni0328", "cedilla": "cedilla"}
    # ç's cedilla under c's foot: the same for ş under s, and Ç's for Ş.
    cedilla_x, _ = style.centre("cedilla")

    def cedilla_shift(letter):
        model, accented = ("C", "Ccedilla") if letter.isupper() else ("c", "ccedilla")
        tail = [p for p in style.points(accented) if p[1] < style.foot(model)[1] - 20]
        own = [p for p in style.points("cedilla") if p[1] < style.foot(model)[1] - 20]
        tail_x, own_x = (min(x for x, _ in tail) + max(x for x, _ in tail)) / 2, (min(x for x, _ in own) + max(x for x, _ in own)) / 2
        return tail_x - own_x - style.foot(model)[0] + style.foot(letter)[0]

    for name, unicode, base, mark in LETTERS:
        advance = font["hmtx"][base][0]
        raised = cap_raise if base.isupper() else 0
        if mark in ("acute", "dot", "breve"):
            component = marks[mark]
            mx, my = style.centre(component)
            # The dot and the breve sit as the dieresis does: they are as symmetric.
            offset = offsets["acutecomb" if component == "acutecomb" else "uni0308"]
            x = style.axis(base, my + raised) + offset - mx
            parts = [(base, 0, 0), (component, x, raised)]
        elif mark == "cedilla":
            parts = [(base, 0, 0), ("cedilla", cedilla_shift(base), 0)]
        elif mark == "ogonek":
            # The hook's top a stroke in from the right end of the letter's foot.
            spans = style.spans(base, ogonek_stroke / 2)
            parts = [(base, 0, 0), ("uni0328", spans[-1][1] - ogonek_stroke, 0)]
        else:  # stroke: across the stem, at its height
            metric, share = STROKE_HEIGHT[base]
            y = (style.cap if metric == "cap" else style.x_height) * share
            left, right = style.spans(base, y)[0]
            x = (left + right) / 2
            shift = max(0, round(bar_half - x + style.font["hmtx"][base][1] * 0.5))
            parts = [(base, shift, 0), ("lslash.bar", x + shift, y)]
            advance += shift
        new_glyph(font, name, composite(parts, metrics=parts[0][1] == 0), advance, unicode)
    return offsets


def kern_like_base(font):
    """Each new letter joins its base letter's kerning: the same classes and pairs.
    The letters are in the order they were added to the font, as Coverage must be."""
    bases = {name: base for name, _, base, _ in LETTERS}
    bases.update({name: base for name, _, base in CYRILLIC_AS_LATIN})
    bases.update({name: base for name, _, base in CYRILLIC_DRAWN if base})
    for lookup in font["GPOS"].table.LookupList.Lookup:
        if lookup.LookupType != 2:
            continue
        for table in lookup.SubTable:
            coverage = table.Coverage.glyphs
            added = [name for name, base in bases.items() if base in coverage]
            if table.Format == 1:
                for name in added:
                    table.PairSet.append(deepcopy(table.PairSet[coverage.index(bases[name])]))
                    coverage.append(name)
                for pair_set in table.PairSet:
                    for record in list(pair_set.PairValueRecord):
                        for name, base in bases.items():
                            if record.SecondGlyph == base:
                                twin = type(record)()
                                twin.__dict__.update(record.__dict__)
                                twin.SecondGlyph = name
                                pair_set.PairValueRecord.append(twin)
                    pair_set.PairValueCount = len(pair_set.PairValueRecord)
            else:
                for name in added:
                    coverage.append(name)
                for name, base in bases.items():
                    if base in table.ClassDef1.classDefs:
                        table.ClassDef1.classDefs[name] = table.ClassDef1.classDefs[base]
                    if base in table.ClassDef2.classDefs:
                        table.ClassDef2.classDefs[name] = table.ClassDef2.classDefs[base]
            # Coverage must stay in glyph order: the new letters come last, in order.
            if table.Format == 1:
                table.PairSetCount = len(table.PairSet)


def merged(draw):
    """A simple glyph of the contours `draw` makes, overlaps merged into one
    outline and turned clockwise, as TrueType fills."""
    path = pathops.Path()
    draw(path.getPen())
    path = pathops.simplify(path, clockwise=True)
    pen = TTGlyphPen(None)
    path.draw(Cu2QuPen(pen, 1.0))
    return pen.glyph()


def upright(style, name, flip):
    """Draws the letter's outline moved by `flip`, a function of upright
    (unslanted) points, slanted again: in the italics a letter turned over or
    mirrored keeps leaning forward."""
    slope = style.slope
    record = DecomposingRecordingPen(style.font.getGlyphSet())
    style.font.getGlyphSet()[name].draw(record)

    def draw(pen):
        for op, args in record.value:
            moved = []
            for point in args:
                if point is None:  # a contour of off-curve points only
                    moved.append(None)
                    continue
                u, v = flip(point[0] - slope * point[1], point[1])
                moved.append((u + slope * v, v))
            getattr(pen, op)(*moved)
    return draw


def bar_top(style, name):
    """The top of the letter's foot bar: the highest line its foot spans more
    than twice a stem."""
    stem = min(right - left for left, right in style.spans("H", style.cap / 4))
    y = 1
    while any(right - left > 2 * stem for left, right in style.spans(name, y + 1)):
        y += 1
    return y


def add_cyrillic(style):
    font, slope, cap = style.font, style.slope, style.cap
    hmtx = font["hmtx"]
    for name, unicode, latin in CYRILLIC_AS_LATIN:
        new_glyph(font, name, composite([(latin, 0, 0)]), hmtx[latin][0], unicode)

    # H's stems, upright, and its crossbar's bottom and top.
    (left0, left1), (right0, right1) = [(a - slope * cap / 4, b - slope * cap / 4) for a, b in style.spans("H", cap / 4)]
    stem = left1 - left0
    crossbar = [y for y in range(round(cap * 0.3), round(cap * 0.7)) if len(style.spans("H", y)) == 1]
    cross0, cross1 = crossbar[0], crossbar[-1] + 1

    def rectangle(pen, u0, y0, u1, y1):
        draw_contour(pen, clockwise([("on", u0, y0), ("on", u1, y0), ("on", u1, y1), ("on", u0, y1)]), slope)

    def turned(name):
        # About the letter's own middle, so it stands on the baseline as it did.
        _, bottom, _, top = style.bounds(name)
        return upright(style, name, lambda u, y: (u, bottom + top - y))

    # The italics are slanted about a line above the baseline, so upright, a
    # letter's box sits off the middle of its advance by this much (H's).
    off_middle = (left0 + right1 - hmtx["H"][0]) / 2

    def mirrored(name):
        axis = hmtx[name][0] + 2 * off_middle
        return upright(style, name, lambda u, y: (axis - u, y))

    def u_ye(pen):
        # Y's arms at two heights: each arm's middle line and half its width, upright.
        high, low = cap * 0.85, cap * 0.65
        arms = []
        for span_high, span_low in zip(style.spans("Y", high), style.spans("Y", low)):
            m_high = (span_high[0] + span_high[1]) / 2 - slope * high
            m_low = (span_low[0] + span_low[1]) / 2 - slope * low
            run = (m_high - m_low) / (high - low)
            arms.append((m_high - run * high, run, (span_high[1] - span_high[0]) / 2))
        (l0, l_run, l_half), (r0, r_run, r_half) = arms
        at = lambda origin, run, y: origin + run * y
        # The right arm from the capitals' top down to the baseline.
        right = [("on", at(r0, r_run, 0) - r_half, 0), ("on", at(r0, r_run, 0) + r_half, 0),
                 ("on", at(r0, r_run, cap) + r_half, cap), ("on", at(r0, r_run, cap) - r_half, cap)]
        # The left arm down into the right one, cut along its right edge.
        meets = lambda side: (r0 + r_half - l0 - side * l_half) / (l_run - r_run)
        y_right, y_left = meets(1), meets(-1)
        left = [("on", at(l0, l_run, cap) - l_half, cap), ("on", at(l0, l_run, cap) + l_half, cap),
                ("on", at(l0, l_run, y_right) + l_half, y_right), ("on", at(l0, l_run, y_left) - l_half, y_left)]
        draw_contour(pen, clockwise(right), slope)
        draw_contour(pen, clockwise(left), slope)

    foot = bar_top(style, "E")
    _, tail_bottom, _, _ = style.bounds("Q")
    reach = stem * TSE_REACH

    def tse(pen):
        rectangle(pen, left0, 0, left1, cap)
        rectangle(pen, right0, 0, right1, cap)
        rectangle(pen, left0, 0, right1 + reach, foot)
        rectangle(pen, right1 + reach - stem * TSE_TAIL, tail_bottom, right1 + reach, foot)

    # Ю's O: its outer left edge a short bar's length right of the stem.
    o_left = style.spans("O", (cross0 + cross1) / 2)[0]
    o_shift = left1 + stem * YU_BAR - (o_left[0] - slope * (cross0 + cross1) / 2)
    o_stroke_middle = (o_left[0] + o_left[1]) / 2 - slope * (cross0 + cross1) / 2 + o_shift

    def yu(pen):
        rectangle(pen, left0, 0, left1, cap)
        rectangle(pen, left0, cross0, o_stroke_middle, cross1)
        style.font.getGlyphSet()["O"].draw(TransformPen(pen, (1, 0, 0, 1, o_shift, 0)))

    drawn = {
        "uni0413": (merged(turned("L")), hmtx["L"][0]),
        "uni0417": (composite([("three", 0, 0)]), hmtx["three"][0]),
        "uni0418": (merged(mirrored("N")), hmtx["N"][0]),
        "uni0423": (merged(u_ye), hmtx["Y"][0]),
        "uni0426": (merged(tse), round(right1 + reach + (hmtx["H"][0] - right1) * TSE_SIDE)),
        "uni042C": (merged(turned("P")), hmtx["P"][0]),
        "uni042E": (merged(yu), round(o_shift + hmtx["O"][0])),
        "uni042F": (merged(mirrored("R")), hmtx["R"][0]),
    }
    for name, unicode, _ in CYRILLIC_DRAWN:
        glyph, advance = drawn[name]
        new_glyph(font, name, glyph, advance, unicode)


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
    font["head"].modified = RELEASED
    leftover = [record.toUnicode() for record in table.names if "D-DIN" in record.toUnicode()]
    if leftover:
        raise SystemExit(f"{postscript}: a Reserved Font Name is left in the name table: {leftover}")


def build(source: str) -> TTFont:
    font = TTFont(UPSTREAM / source, recalcTimestamp=False)
    style = Style(font)
    ogonek_stroke = add_marks(style)
    bar_half = add_stroke_bar(style)
    offsets = add_letters(style, ogonek_stroke, bar_half)
    add_cyrillic(style)
    kern_like_base(font)
    os2 = font["OS/2"]
    os2.recalcUnicodeRanges(font)
    os2.ulCodePageRange1 |= (1 << 1) | (1 << 4)  # Latin 2 (Eastern Europe), Turkish
    font["maxp"].recalc(font)
    return font, offsets


def main() -> None:
    FONTS.mkdir(exist_ok=True)
    for source, (family, style) in STYLES.items():
        font, offsets = build(source)
        rename(font, family, style)
        stem = f"{family.replace(' ', '')}-{style}"
        font.save(FONTS / f"{stem}.ttf")
        font.flavor = "woff2"
        font.save(FONTS / f"{stem}.woff2")
        print(f"fonts/{stem}.ttf  (acute {offsets['acutecomb']:+.0f}, dot and breve {offsets['uni0308']:+.0f} units right of the letter's middle)")


if __name__ == "__main__":
    main()
