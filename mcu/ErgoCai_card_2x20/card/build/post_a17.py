#!/usr/bin/env python3
"""Clean a routed card16/card17 board before the GND post-processing (post_a17: the pad-mask silk rule for every
footprint but J1 / J3, so the charger's U2 and D1 are covered too).
1. trim track stubs left dangling (a pre-routed stub the router joined part-way along): a dangling end moves back
   to the farthest point where another track of the net ends on the segment, or the segment goes; repeated;
2. optionally leave nets unconnected on purpose: their pads lose the net and their tracks go (fingers, balls NC);
3. silk the DRC flags: drop J3's pin-1 number (0.8 mm text), drop J1 silk within 0.2 mm of the board edge, drop X1 / X2 silk
   that comes within 0.1 mm of any pad's solder-mask opening; a signal via whose tracks all use one layer becomes short tracks from its centre.
Usage: post_a17.py in.kicad_pcb out.kicad_pcb [NC_NET ...]"""
import sys
import pcbnew
import kseed  # noqa: F401  (deterministic UUIDs)

src, dst = sys.argv[1:3]
NC = set(sys.argv[3:])
b = pcbnew.LoadBoard(src)
uid = lambda it: it.m_Uuid.AsString()
GRAVE = []   # removed items stay referenced until the board is saved: freeing their wrappers mid-run broke later SWIG calls


def drop_item(it):
    b.Remove(it)
    GRAVE.append(it)


def touches(p, it, layer):
    if it.Type() == pcbnew.PCB_PAD_T:
        return it.IsOnLayer(layer) and it.GetEffectiveShape(layer).Collide(pcbnew.VECTOR2I(p), 0)
    if it.Type() == pcbnew.PCB_VIA_T:
        return (it.GetPosition() - p).EuclideanNorm() <= it.GetWidth(pcbnew.F_Cu) // 2
    if it.GetLayer() != layer:
        return False
    return on_segment(p, it, strict=True)


def on_segment(p, t, strict=False):
    # SHAPE_SEGMENT::Collide(p, 0) by hand. On board z13 of round 17 one track's GetStart() / GetEnd() came back as a bare
    # 'VECTOR2< int > *' SwigPyObject and its GetEffectiveShape() as a bare SwigPyObject; VECTOR2I() takes the pointer.
    A, B = pcbnew.VECTOR2I(t.GetStart()), pcbnew.VECTOR2I(t.GetEnd())
    ax, ay, bx, by = A.x, A.y, B.x, B.y
    dx, dy = bx - ax, by - ay
    L2 = dx * dx + dy * dy
    u = 0.0 if L2 == 0 else max(0.0, min(1.0, ((p.x - ax) * dx + (p.y - ay) * dy) / L2))
    ex, ey = ax + u * dx - p.x, ay + u * dy - p.y
    # strict: a track's end on another track's edge (exactly half its width from its centre line) is not joined to it
    # for KiCad's DRC (track_dangling), so it is not joined here either and the end gets trimmed
    d2, r2 = ex * ex + ey * ey, (t.GetWidth() // 2) ** 2
    return d2 < r2 if strict else d2 <= r2


if NC:
    nc0 = b.GetNetInfo().GetNetItem(0)
    for fp in b.GetFootprints():
        for p in fp.Pads():
            if p.GetNetname() in NC:
                p.SetNet(nc0)
    for t in list(b.GetTracks()):
        if t.GetNetname() in NC:
            drop_item(t)
    print("left unconnected:", sorted(NC))

changed = 0
for _ in range(20):
    by_net = {}
    for fp in b.GetFootprints():
        for p in fp.Pads():
            by_net.setdefault(p.GetNetCode(), []).append(p)
    for t in b.GetTracks():
        by_net.setdefault(t.GetNetCode(), []).append(t)
    acted = False
    for t in list(b.GetTracks()):
        if t.Type() != pcbnew.PCB_TRACE_T or t.GetNetCode() == 0:
            continue
        L = t.GetLayer()
        others = [it for it in by_net[t.GetNetCode()] if uid(it) != uid(t)]
        s, e = pcbnew.VECTOR2I(t.GetStart()), pcbnew.VECTOR2I(t.GetEnd())
        s_ok = any(touches(s, it, L) for it in others)
        e_ok = any(touches(e, it, L) for it in others)
        if s_ok and e_ok:
            continue
        if not s_ok and not e_ok:
            continue          # an island: leave it for the DRC to report
        keep, loose = (s, e) if s_ok else (e, s)
        # other items that sit on this segment: track ends of the net, vias, pads
        cands = []
        for it in others:
            pts = []
            if it.Type() == pcbnew.PCB_TRACE_T and it.GetLayer() == L:
                pts = [it.GetStart(), it.GetEnd()]
            elif it.Type() == pcbnew.PCB_VIA_T:
                pts = [it.GetPosition()]
            for q in pts:
                q = pcbnew.VECTOR2I(q)
                if q != keep and on_segment(q, t):
                    cands.append(q)
        if cands:
            far = max(cands, key=lambda q: (q - keep).EuclideanNorm())
            # the dangling end moves back to the projection of `far` on the segment (VECTOR2I.Resize() returns a bare
            # 'VECTOR2< int > *' in KiCad 9's Python, so by hand)
            vx, vy = loose.x - keep.x, loose.y - keep.y
            n2 = max(vx * vx + vy * vy, 1)
            u = ((far.x - keep.x) * vx + (far.y - keep.y) * vy) / n2
            d = pcbnew.VECTOR2I(int(round(keep.x + u * vx)), int(round(keep.y + u * vy)))
            if (d - keep).EuclideanNorm() < pcbnew.FromMM(0.005):
                drop_item(t)
                what = "drop"
            else:
                if s_ok:
                    t.SetEnd(d)
                else:
                    t.SetStart(d)
                what = "trim"
        else:
            drop_item(t)
            what = "drop"
        print(what, t.GetNetname(), b.GetLayerName(L), "%.3f %.3f" % (pcbnew.ToMM(loose.x) - 100, pcbnew.ToMM(loose.y) - 100))
        changed += 1
        acted = True
        break
    if not acted:
        break

# a signal via whose tracks all leave on one layer does nothing (the router left an escape via on the neck's layer)
for v in [t for t in b.GetTracks() if t.Type() == pcbnew.PCB_VIA_T and t.GetNetname() != "GND"]:
    lay = set()
    for t in b.GetTracks():
        if t.Type() == pcbnew.PCB_TRACE_T and t.GetNetCode() == v.GetNetCode():
            for q in (t.GetStart(), t.GetEnd()):
                if (q - v.GetPosition()).EuclideanNorm() <= v.GetWidth(pcbnew.F_Cu) // 2:
                    lay.add(t.GetLayer())
            # a track that runs through the via's centre joins it too (the router may drop a via on a pre-routed
            # track's middle: centring the USB-C put VSYS's via on its F.Cu stub, and the via went)
            if on_segment(v.GetPosition(), t):
                lay.add(t.GetLayer())
    if len(lay) <= 1:
        # replace it by short tracks from its centre to every track end it held
        c = v.GetPosition()
        for t in [t for t in b.GetTracks() if t.Type() == pcbnew.PCB_TRACE_T and t.GetNetCode() == v.GetNetCode()]:
            for q in (t.GetStart(), t.GetEnd()):
                if q != c and (q - c).EuclideanNorm() <= v.GetWidth(pcbnew.F_Cu) // 2:
                    nt = pcbnew.PCB_TRACK(b)
                    nt.SetStart(c)
                    nt.SetEnd(q)
                    nt.SetWidth(t.GetWidth())
                    nt.SetLayer(t.GetLayer())
                    nt.SetNet(v.GetNet())
                    b.Add(nt)
        print("one-layer via -> track", v.GetNetname(), "%.3f %.3f" % (pcbnew.ToMM(c.x) - 100, pcbnew.ToMM(c.y) - 100), [b.GetLayerName(L) for L in lay])
        drop_item(v)

edge = pcbnew.SHAPE_POLY_SET()
b.GetBoardPolygonOutlines(edge)
allpads = [p for f in b.GetFootprints() for p in f.Pads() if p.IsOnLayer(pcbnew.F_Mask)]
removals = []
for fp in b.GetFootprints():
    ref = fp.GetReference()
    items = [x for x in fp.GraphicalItems()]
    if ref == "J3":
        for it in items:
            if it.Type() == pcbnew.PCB_TEXT_T and it.GetLayer() == pcbnew.F_SilkS:
                removals.append((fp, it, "J3 text"))
    if ref == "J3":
        continue
    for it in items:
        if it.Type() != pcbnew.PCB_SHAPE_T or it.GetLayer() != pcbnew.F_SilkS:
            continue
        sh = it.GetEffectiveShape()
        bad = False
        if ref == "J1":
            for k in (it.GetStart(), it.GetEnd()):
                if not edge.Contains(k) or edge.SquaredDistance(k) < pcbnew.FromMM(0.2) ** 2:
                    bad = True
        else:
            for p in allpads:
                if p.GetEffectiveShape(pcbnew.F_Mask).Collide(sh, pcbnew.FromMM(0.1) + it.GetWidth() // 2):  # the shape is the centre line
                    bad = True
        if bad:
            removals.append((fp, it, ref + " silk"))
for fp, it, what in removals:
    fp.Remove(it)
    print("drop", what)
pcbnew.SaveBoard(dst, b)
print("tracks changed", changed, "saved", dst)
