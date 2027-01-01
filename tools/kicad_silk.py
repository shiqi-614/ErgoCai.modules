# A KiCad board's silkscreen as tools/silk_min.py brings it up to a fab's minimums and tools/jlc_geo.py measures it:
# the silk layers and the mask layer beside each, the items on them (the board's own and its footprints'), the pads'
# solder-mask openings, and how near a shape comes to a set of shapes (jlc_geo.py measures its pads' gap to other
# copper with it too). Run it where KiCad 9's Python is, e.g. the kicad/kicad:9.0.2 image.
import pcbnew

SILK = {pcbnew.F_SilkS: pcbnew.F_Mask, pcbnew.B_SilkS: pcbnew.B_Mask}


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
    """the openings (or any (shape, bounding box, name)) whose bounding box comes within reach of the item's"""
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
    return (pcbnew.ToMM(best[0]), best[1]) if best else (None, None)
