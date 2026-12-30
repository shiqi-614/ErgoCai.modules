#!/usr/bin/env python3
"""Post-process a routed card16 board (kicad-headless-board-design step 8, 4-layer form).

1. a GND via beside every small part's GND pad (and each GND finger), joined by a short F/B track;
2. a stitching grid of GND vias where every layer's GND fill is solid;
3. a GND via in every zone fragment that has none; fill and check again (up to 3 times).
Every via is checked against the other copper on every layer (0.1 + margin), all pads of any net
(no via in or touching a pad), holes (0.2 hole to hole and copper to hole), the board edge (0.25),
the rule areas (antenna: no vias; screws: no copper) and every courtyard (centre outside).
Usage: post16.py board.kicad_pcb card16.json out.kicad_pcb [grid_mm]
"""
import json
import math
import sys

import pcbnew
import kseed  # noqa: F401  (deterministic UUIDs)

src, spec_path, dst = sys.argv[1:4]
GRID = float(sys.argv[4]) if len(sys.argv) > 4 else 4.5
PADS_ONLY = len(sys.argv) > 5 and sys.argv[5] == "pads"   # before routing: only the vias beside GND pads
spec = json.load(open(spec_path))
b = pcbnew.LoadBoard(src)
mm = pcbnew.FromMM
tomm = pcbnew.ToMM
V = lambda x, y: pcbnew.VECTOR2I(mm(x), mm(y))
O = (100.0, 100.0)
CU = [pcbnew.F_Cu, pcbnew.In1_Cu, pcbnew.In2_Cu, pcbnew.B_Cu] if spec["layers"] == 4 else [pcbnew.F_Cu, pcbnew.B_Cu]
CLR, HOLE_CLR, H2H, EDGE, MARGIN = 0.1, 0.2, 0.2, 0.25, 0.01
gnd = b.FindNet("GND")
# the GND stubs' directions: the pad's outward direction, then 22.5 degrees either side and so on to 90; with the
# spec's 'stub_step_deg', that direction rounded to a multiple of the step, then the step either side to 90
STEP = spec['spec'].get('stub_step_deg')
GV = (0.45, 0.2)
SV = (0.35, 0.15)

for fp in b.GetFootprints():
    fp.BuildCourtyardCaches()
courtyards = [(fp.GetReference(), fp.GetCourtyard(pcbnew.F_CrtYd)) for fp in b.GetFootprints()]
outline = pcbnew.SHAPE_POLY_SET()
b.GetBoardPolygonOutlines(outline)


def poly(pts):
    ch = pcbnew.SHAPE_LINE_CHAIN()
    for x, y in pts:
        ch.Append(mm(O[0] + x), mm(O[1] + y))
    ch.SetClosed(True)
    ps = pcbnew.SHAPE_POLY_SET()
    ps.AddOutline(ch)
    return ps


no_via = [poly(r["pts"]) for r in spec["rule_areas"] if not r["rule"]["vias"]]


class Obstacles:
    """Copper and holes on the board, with bounding boxes for a quick pre-filter."""

    def __init__(self):
        self.items = []  # (layer, netcode, is_pad, shape, bbox)
        self.holes = []  # (x, y, r) in mm
        for fp in b.GetFootprints():
            for p in fp.Pads():
                for L in CU:
                    if p.IsOnLayer(L) and p.GetAttribute() != pcbnew.PAD_ATTRIB_NPTH:
                        self.add(L, p.GetNetCode(), True, p.GetEffectiveShape(L), p.GetBoundingBox(), p.m_Uuid.AsString())
                if p.GetDrillSize().x > 0:
                    c = p.GetPosition()
                    self.holes.append((tomm(c.x), tomm(c.y), tomm(max(p.GetDrillSize().x, p.GetDrillSize().y)) / 2))
        for t in b.GetTracks():
            self.add_track(t)

    def add(self, L, net, is_pad, shape, bbox, uid=None):
        self.items.append((L, net, is_pad, shape, (tomm(bbox.GetLeft()), tomm(bbox.GetTop()),
                                                  tomm(bbox.GetRight()), tomm(bbox.GetBottom())), uid))

    def add_track(self, t):
        if t.Type() == pcbnew.PCB_VIA_T:
            for L in CU:
                self.add(L, t.GetNetCode(), False, t.GetEffectiveShape(L), t.GetBoundingBox())
            c = t.GetPosition()
            self.holes.append((tomm(c.x), tomm(c.y), tomm(t.GetDrillValue()) / 2))
        else:
            self.add(t.GetLayer(), t.GetNetCode(), False, t.GetEffectiveShape(t.GetLayer()), t.GetBoundingBox())

    def clear(self, shape, layer, net, bbox, own_pad=None):
        """True if `shape` on `layer` keeps CLR from other nets' copper and from every pad."""
        x0, y0, x1, y1 = bbox
        for L, n, is_pad, s, (a0, b0, a1, b1), uid in self.items:
            if L != layer or a0 > x1 + 0.5 or a1 < x0 - 0.5 or b0 > y1 + 0.5 or b1 < y0 - 0.5:
                continue
            if n == net and not is_pad:
                continue
            if is_pad and n == net and own_pad is not None and uid == own_pad:
                continue
            if s.Collide(shape, mm(CLR + MARGIN)):
                return False
        return True


obs = Obstacles()


def make_via(x, y, size):
    v = pcbnew.PCB_VIA(b)
    v.SetPosition(V(x, y))
    v.SetViaType(pcbnew.VIATYPE_THROUGH)
    v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
    for L in CU:
        v.SetWidth(L, mm(size[0]))
    v.SetDrill(mm(size[1]))
    v.SetNet(gnd)
    return v


def via_ok(x, y, size):
    r, hr = size[0] / 2, size[1] / 2
    P = V(x, y)
    # board edge: the whole via plus the edge clearance inside the outline
    if not outline.Contains(P) or outline.Outline(0).SquaredDistance(P, True) < mm(EDGE + r + MARGIN) ** 2:
        return False
    for ps in no_via:
        if ps.Contains(P) or ps.Outline(0).SquaredDistance(P, True) < mm(r + MARGIN) ** 2:
            return False
    for ref, cy in courtyards:
        if ref not in ("U1", "J3") and cy.OutlineCount() and cy.Contains(P):
            return False
    for hx, hy, hrr in obs.holes:
        d = math.hypot(hx - x, hy - y)
        if d - hrr - hr < H2H + MARGIN or d - hrr - r < HOLE_CLR + MARGIN:
            return False
    v = make_via(x, y, size)
    bb = (x - r, y - r, x + r, y + r)
    return all(obs.clear(v.GetEffectiveShape(L), L, gnd.GetNetCode(), bb) for L in CU)


def track_ok(p0, p1, layer, w, own_pad):
    t = pcbnew.PCB_TRACK(b)
    t.SetStart(V(*p0)); t.SetEnd(V(*p1)); t.SetWidth(mm(w)); t.SetLayer(layer); t.SetNet(gnd)
    bb = (min(p0[0], p1[0]) - w, min(p0[1], p1[1]) - w, max(p0[0], p1[0]) + w, max(p0[1], p1[1]) + w)
    return obs.clear(t.GetEffectiveShape(layer), layer, gnd.GetNetCode(), bb, own_pad), t


added = {"pad": 0, "grid": 0, "frag": 0}


def place(x, y, size, kind, stub=None):
    v = make_via(x, y, size)
    b.Add(v)
    obs.add_track(v)
    if stub is not None:
        b.Add(stub)
        obs.add_track(stub)
    added[kind] += 1
    return v


# 1. a via beside each small part's GND pad
SKIP = {"U1", "J1", "AE1"}
failed = []
for fp in b.GetFootprints():
    if fp.GetReference() in SKIP:
        continue
    c = fp.GetPosition()
    cx, cy = tomm(c.x), tomm(c.y)
    for p in fp.Pads():
        if p.GetNetname() != "GND" or p.GetAttribute() not in (pcbnew.PAD_ATTRIB_SMD, pcbnew.PAD_ATTRIB_CONN):
            continue
        L = pcbnew.F_Cu if p.IsOnLayer(pcbnew.F_Cu) else pcbnew.B_Cu
        pc = p.GetPosition()
        px, py = tomm(pc.x), tomm(pc.y)
        own = p.m_Uuid.AsString()
        psh = p.GetEffectiveShape(L)
        if any(t.GetNetCode() == gnd.GetNetCode() and t.IsOnLayer(L) and t.GetEffectiveShape(L).Collide(psh, 0)
               for t in b.GetTracks()):
            continue  # the router already gave this pad its stub and via
        if fp.GetReference() == "J3":
            dirs = [0.0]  # fingers: straight in from the inner end
        else:
            a = math.atan2(py - cy, px - cx) if (px, py) != (cx, cy) else 0.0
            if STEP:
                s = math.radians(STEP)
                a = round(a / s) * s
                dirs = [a] + [a + sg * i * s for i in range(1, int(round(90 / STEP)) + 1) for sg in (1, -1)]
            else:
                dirs = [a + k * math.pi / 8 for k in (0, 1, -1, 2, -2, 3, -3, 4, -4)]
        best = None
        for size in (GV, SV):
            for d in dirs:
                for step in range(0, 40):
                    dist = 0.3 + 0.05 * step
                    x, y = px + dist * math.cos(d), py + dist * math.sin(d)
                    if not via_ok(x, y, size):
                        continue
                    good, t = track_ok((px, py), (x, y), L, 0.2, own)
                    if good:
                        best = (x, y, size, t)
                        break
                if best:
                    break
            if best:
                break
        if best:
            place(best[0], best[1], best[2], "pad", best[3])
        else:
            failed.append("%s.%s" % (fp.GetReference(), p.GetNumber()))

if PADS_ONLY:
    pcbnew.SaveBoard(dst, b)
    print("added", added, "pad vias failed", failed)
    sys.exit(0)
filler = pcbnew.ZONE_FILLER(b)
filler.Fill(b.Zones())


def filled_everywhere(x, y, r):
    pts = [V(x + r * math.cos(k * math.pi / 4), y + r * math.sin(k * math.pi / 4)) for k in range(8)] + [V(x, y)]
    for z in b.Zones():
        if z.GetNetname() != "GND":
            continue
        for L in z.GetLayerSet().CuStack():
            fl = z.GetFilledPolysList(L)
            if not all(fl.Contains(q) for q in pts):
                return False
    return True


# 2. stitching grid where every GND layer is filled
bb = b.GetBoardEdgesBoundingBox()
x0, y0, x1, y1 = tomm(bb.GetLeft()), tomm(bb.GetTop()), tomm(bb.GetRight()), tomm(bb.GetBottom())
gy = y0 + GRID / 2
while gy < y1:
    gx = x0 + GRID / 2
    while gx < x1:
        done = False
        for dx, dy in [(0, 0)] + [(0.25 * i * math.cos(k * math.pi / 4), 0.25 * i * math.sin(k * math.pi / 4))
                                  for i in (1, 2, 3, 4) for k in range(8)]:
            x, y = gx + dx, gy + dy
            if via_ok(x, y, GV) and filled_everywhere(x, y, GV[0] / 2 + 0.2):
                place(x, y, GV, "grid")
                done = True
                break
        gx += GRID
    gy += GRID
filler.Fill(b.Zones())


# 3. a via in every GND fragment without one
def gnd_points():
    pts = []
    for t in b.GetTracks():
        if t.Type() == pcbnew.PCB_VIA_T and t.GetNetCode() == gnd.GetNetCode():
            pts.append(t.GetPosition())
    for fp in b.GetFootprints():
        for p in fp.Pads():
            if p.GetNetCode() == gnd.GetNetCode() and p.GetDrillSize().x > 0:
                pts.append(p.GetPosition())
    return pts


lonely = []
for rnd in range(3):
    lonely = []
    gp = gnd_points()
    for z in b.Zones():
        if z.GetNetname() != "GND":
            continue
        for L in z.GetLayerSet().CuStack():
            fl = z.GetFilledPolysList(L)
            for i in range(fl.OutlineCount()):
                frag = pcbnew.SHAPE_POLY_SET()
                frag.AddOutline(fl.Outline(i))
                for h in range(fl.HoleCount(i)):
                    frag.AddHole(fl.Hole(i, h))
                if any(frag.Contains(q) for q in gp):
                    continue
                fb = frag.BBox()
                fx0, fy0, fx1, fy1 = tomm(fb.GetLeft()), tomm(fb.GetTop()), tomm(fb.GetRight()), tomm(fb.GetBottom())
                ok = False
                for size in (GV, SV):
                    y = fy0
                    while y <= fy1 and not ok:
                        x = fx0
                        while x <= fx1 and not ok:
                            P = V(x, y)
                            if frag.Contains(P) and frag.Outline(0).SquaredDistance(P, True) >= mm(size[0] / 2) ** 2 \
                                    and via_ok(x, y, size):
                                place(x, y, size, "frag")
                                gp.append(P)
                                ok = True
                            x += 0.05
                        y += 0.05
                    if ok:
                        break
                if not ok:
                    lonely.append((pcbnew.LayerName(L), round(fx0, 2), round(fy0, 2), round(fx1, 2), round(fy1, 2)))
    filler.Fill(b.Zones())
    if not lonely:
        break

pcbnew.SaveBoard(dst, b)
print("added", added, "pad vias failed", failed, "fragments without a via", lonely)
