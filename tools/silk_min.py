#!/usr/bin/env python3
# Brings a board's silkscreen up to a fab's minimums, the defaults JLCPCB's (jlcpcb.com/capabilities/pcb-capabilities,
# "Legend": line width 0.15 mm, text height 1.0 mm, a text's stroke 1:6 of its height, pad to silkscreen 0.15 mm), on
# the board's own items and on its footprints', both silk layers:
# - a stroked shape (line, arc, circle, rectangle, polygon outline) thinner than --line gets --line; a filled shape
#   with no stroke stays as it is;
# - a visible text lower than --text gets that height, and its stroke at least --stroke and 1/--ratio of its height (up
#   to the next 0.01 mm); its width (each character's) stays, so the text is no longer than it was and nothing new
#   comes into its way along it;
# - a line that comes nearer than --pad-gap to a pad's solder-mask opening on its side (as the Gerbers open it) is cut
#   back to that gap, in two where the pad is beside its middle, or goes if nothing is left; a circle round a pad (its
#   centre in the pad's opening) grows until it clears the pad by the gap (its radius to 0.01 mm).
# Anything else nearer than the gap (a text, an arc, a rectangle or a polygon) is listed, and stays: move it on the
# board. The new pieces' UUIDs are seeded from the input file, so the same board in gives the same board out.
# Run it where KiCad 9's Python is, e.g. the kicad/kicad:9.0.2 image.
# usage: python3 tools/silk_min.py <in.kicad_pcb> <out.kicad_pcb> [--line 0.15] [--text 1.0] [--stroke 0.15]
#                                  [--ratio 6] [--pad-gap 0.15]
import argparse
import sys
import zlib

import pcbnew

SILK = {pcbnew.F_SilkS: pcbnew.F_Mask, pcbnew.B_SilkS: pcbnew.B_Mask}
STEP = 1000  # nm: where a cut line ends, to within this
TEXT_TYPES = (pcbnew.PCB_TEXT_T, pcbnew.PCB_FIELD_T)


def mm(v):
    return pcbnew.ToMM(v)


def silk_items(board):
    """(owner, item) for every item on a silk layer: the board's drawings and each footprint's graphics and fields"""
    for it in board.GetDrawings():
        yield 'board', it
    for fp in board.GetFootprints():
        for it in list(fp.GraphicalItems()) + list(fp.GetFields()):
            yield fp.GetReference(), it


def openings(board):
    """{mask layer: [(shape, bounding box, 'REF.pad')]}"""
    out = {m: [] for m in SILK.values()}
    for fp in board.GetFootprints():
        for p in fp.Pads():
            for m in out:
                if p.IsOnLayer(m):
                    out[m].append((p.GetEffectiveShape(m), p.GetBoundingBox(), '%s.%s' % (fp.GetReference(), p.GetNumber())))
    return out


def near(item, opens, reach):
    bb = item.GetBoundingBox()
    bb.Inflate(reach)
    return [o for o in opens if bb.Intersects(o[1])]


def gap(shape, opens):
    """the smallest gap from a shape to the openings, and whose, to 1 um (None: none within 1 mm)"""
    best = None
    for osh, _, name in opens:
        if osh.Collide(shape, 1):
            return 0.0, name
        lo, hi = 0, pcbnew.FromMM(1.0)
        if not osh.Collide(shape, hi):
            continue
        while hi - lo > 1000:
            mid = (lo + hi) // 2
            if osh.Collide(shape, mid):
                hi = mid
            else:
                lo = mid
        if best is None or hi < best[0]:
            best = (hi, name)
    return (mm(best[0]), best[1]) if best else (None, None)


def cut_line(fp_or_board, it, opens, clear):
    """the pieces of a line that keep the gap; returns what it did, or None"""
    a, b = it.GetStart(), it.GetEnd()
    dx, dy = b.x - a.x, b.y - a.y
    n = max(2, int((dx * dx + dy * dy) ** 0.5 // STEP))
    good = []
    for i in range(n + 1):
        p = pcbnew.VECTOR2I(a.x + round(dx * i / n), a.y + round(dy * i / n))
        good.append(not any(o[0].Collide(p, clear) for o in opens))
    if all(good):
        return None
    runs, start = [], None
    for i, g in enumerate(good + [False]):
        if g and start is None:
            start = i
        elif not g and start is not None:
            runs.append((start, i - 1))
            start = None
    pts = lambda i: pcbnew.VECTOR2I(a.x + round(dx * i / n), a.y + round(dy * i / n))
    minlen = it.GetWidth()
    runs = [(s, e) for s, e in runs if ((pts(e).x - pts(s).x) ** 2 + (pts(e).y - pts(s).y) ** 2) ** 0.5 >= minlen]
    was = mm(int((dx * dx + dy * dy) ** 0.5))
    if not runs:
        fp_or_board.Remove(it)
        GRAVE.append(it)
        return 'removed (%.3f long)' % was
    first = True
    for s, e in runs:
        piece = it if first else it.Duplicate().Cast()
        piece.SetStart(pts(s))
        piece.SetEnd(pts(e))
        if not first:
            fp_or_board.Add(piece)
        first = False
    kept = sum(((pts(e).x - pts(s).x) ** 2 + (pts(e).y - pts(s).y) ** 2) ** 0.5 for s, e in runs)
    return 'cut to %d piece%s, %.3f of %.3f long' % (len(runs), 's' if len(runs) > 1 else '', mm(int(kept)), was)


def grow_circle(it, osh, gap_nm):
    """a circle round a pad: its radius up until the ring clears the pad by the gap"""
    c = it.GetCenter()
    r0 = it.GetRadius()
    lo, hi = r0, r0 + pcbnew.FromMM(2.0)
    while hi - lo > 1000:
        mid = (lo + hi) // 2
        it.SetEnd(pcbnew.VECTOR2I(c.x + mid, c.y))
        if osh.Collide(it.GetEffectiveShape(), gap_nm):
            lo = mid
        else:
            hi = mid
    hi = -(-hi // 10000) * 10000  # up to the next 0.01 mm
    it.SetEnd(pcbnew.VECTOR2I(c.x + hi, c.y))
    return 'radius %.3f -> %.3f' % (mm(r0), mm(hi))


GRAVE = []  # removed items stay referenced until the board is saved


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('src')
    ap.add_argument('dst')
    ap.add_argument('--line', type=float, default=0.15, help='mm, the thinnest silk line')
    ap.add_argument('--text', type=float, default=1.0, help='mm, the lowest silk text')
    ap.add_argument('--stroke', type=float, default=0.15, help="mm, the thinnest text stroke")
    ap.add_argument('--ratio', type=float, default=6, help="a text's height over its stroke, at most (0: any)")
    ap.add_argument('--pad-gap', type=float, default=0.15, help='mm, silk to a solder-mask opening')
    a = ap.parse_args()
    pcbnew.KIID.SeedGenerator(zlib.crc32(open(a.src, 'rb').read()))
    board = pcbnew.LoadBoard(a.src)
    LINE, TEXT, STROKE, GAP = (pcbnew.FromMM(v) for v in (a.line, a.text, a.stroke, a.pad_gap))
    opens = openings(board)
    owners = {fp.GetReference(): fp for fp in board.GetFootprints()}
    widened, scaled, fixed, left = {}, [], [], []
    for owner, it in list(silk_items(board)):
        L = it.GetLayer()
        if L not in SILK:
            continue
        if it.Type() in TEXT_TYPES:
            if not it.IsVisible() or not it.GetText():
                continue
            h, w, t = it.GetTextHeight(), it.GetTextWidth(), it.GetTextThickness()
            need = max(STROKE, -(-int(max(h, TEXT) / a.ratio) // 10000) * 10000 if a.ratio else 0)
            if h < TEXT or t < need:
                it.SetTextSize(pcbnew.VECTOR2I(w, max(h, TEXT)))
                it.SetTextThickness(max(t, need))
                scaled.append('%s "%s" %.2f/%.2f -> %.2f/%.2f (width %.2f)' % (owner, it.GetText(), mm(h), mm(t),
                              mm(it.GetTextHeight()), mm(it.GetTextThickness()), mm(w)))
        elif it.Type() == pcbnew.PCB_SHAPE_T:
            wid = it.GetWidth()
            if wid == 0 and it.IsSolidFill():
                continue
            if wid < LINE:
                it.SetWidth(LINE)
                key = '%s %.2f' % (owner, mm(wid))
                widened[key] = widened.get(key, 0) + 1
        else:
            left.append('%s %s on %s: not a text or a shape, not checked' % (owner, it.GetClass(), board.GetLayerName(L)))
            continue
    # the gap to the pads, after the widths
    for owner, it in list(silk_items(board)):
        L = it.GetLayer()
        if L not in SILK or (it.Type() in TEXT_TYPES and (not it.IsVisible() or not it.GetText())):
            continue
        if it.Type() not in TEXT_TYPES + (pcbnew.PCB_SHAPE_T,):
            continue
        if it.Type() == pcbnew.PCB_SHAPE_T and it.GetWidth() == 0 and it.IsSolidFill():
            continue
        cand = near(it, opens[SILK[L]], GAP + pcbnew.FromMM(0.5))
        g, name = gap(it.GetEffectiveShape(), cand)
        if g is None or g >= a.pad_gap - 0.0005:
            continue
        what = '%s %s on %s, %.3f from %s' % (owner, 'text "%s"' % it.GetText() if it.Type() in TEXT_TYPES
                                             else it.SHAPE_T_asString(), board.GetLayerName(L), g, name)
        parent = board if owner == 'board' else owners[owner]
        if it.Type() == pcbnew.PCB_SHAPE_T and it.GetShape() == pcbnew.SHAPE_T_SEGMENT:
            fixed.append('%s: %s' % (what, cut_line(parent, it, cand, GAP + it.GetWidth() // 2 + STEP)))
        elif it.Type() == pcbnew.PCB_SHAPE_T and it.GetShape() == pcbnew.SHAPE_T_CIRCLE and any(
                o[0].Collide(it.GetCenter(), 1) for o in cand):
            osh = next(o[0] for o in cand if o[0].Collide(it.GetCenter(), 1))
            fixed.append('%s: %s' % (what, grow_circle(it, osh, GAP + STEP)))
        else:
            left.append(what)
    pcbnew.SaveBoard(a.dst, board)
    for k in sorted(widened):
        print('line %s mm -> %.2f: %d' % (k, a.line, widened[k]))
    for s in scaled:
        print('text', s)
    for s in fixed:
        print('pad gap', s)
    for s in left:
        print('LEFT', s)
    print('%d lines widened, %d texts made higher or bolder, %d cut or grown for the pad gap, %d left to move by hand'
          % (sum(widened.values()), len(scaled), len(fixed), len(left)))


if __name__ == '__main__':
    main()
