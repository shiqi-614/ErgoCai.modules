#!/usr/bin/env python3
"""Sequential grid router for the card16/card17 boards, with exact clearances: pcbnew + numpy + astar.so (C A*).
route22 (round 17) = route21 with the layer stack and the grid taken from the board: 4 layers route
F.Cu / In2.Cu / B.Cu (In1 is the GND plane), 2 layers route F.Cu / B.Cu (the GND pours on both, stitched later);
the grid covers the board outline (round 17's card is 54.5 mm long); plan layers the board lacks are skipped; a GND
stub ends on In2 (4 layers: its via meets In1) or B (2 layers: its via meets the B pour).

0.05 mm grid over the routed layers; 8 directions with
bend costs; through vias 0.35/0.15. Nets are routed one connection at a time in the plan's order; each new track
and via becomes an obstacle for the next. For every track width the router keeps a raster of the cells a centreline
of that width may not use: the exact distance from the cell centre to every other net's copper (pads as polygons,
tracks as capsules, vias as discs) against w/2 + 0.1 + a 0.02 mm margin (the margin covers the corner of a diagonal
grid step). Edge 0.25, NPTH hole 0.2, hole to hole 0.2, no via in or touching any pad, no via centre in a small
part's or the USB's courtyard, nothing new in the rule areas.
Usage: route20.py in.kicad_pcb plan.json out.kicad_pcb
plan.json: {"defaults": {...}, "order": [[net, {opts}], ...]}
  opts: w, cost {layer: factor}, via (mm), zones [{"r": [x0, y0, x1, y1] card mm, "layers": [...], "mul": f | "block": 1}],
        vzones [{"r": [...]}] (no vias), win (search margin mm)
"""
import ctypes
import json
import math
import os
import sys
import time

import numpy as np
import pcbnew
import kseed  # noqa: F401  (deterministic UUIDs)

IN, PLAN, OUT = sys.argv[1:4]
plan = json.load(open(PLAN))
b = pcbnew.LoadBoard(IN)
mm = pcbnew.FromMM
tomm = pcbnew.ToMM
lib = ctypes.CDLL(os.environ.get("ASTAR_SO", "/w/work/astar.so"))  # build.sh: ASTAR_SO=/w/run/astar.so
lib.astar.restype = ctypes.c_int
P_F = ctypes.POINTER(ctypes.c_float)
P_U8 = ctypes.POINTER(ctypes.c_uint8)
P_I = ctypes.POINTER(ctypes.c_int)
lib.astar.argtypes = [ctypes.c_int, ctypes.c_int, ctypes.c_int, P_F, P_F, ctypes.c_float, ctypes.c_float,
                      ctypes.c_float, P_U8, P_U8, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int, P_I,
                      ctypes.c_int]

G = 0.05
OX, OY = 100.0, 100.0                          # board mm of the card frame's origin
_bb = b.GetBoardEdgesBoundingBox()
_gy = plan.get("grid_y")                       # optional [y0, y1] card mm: a smaller grid when only a part needs routing
X0 = math.floor((tomm(_bb.GetLeft()) - 0.5) / G) * G
Y0 = math.floor(((OY + _gy[0]) if _gy else (tomm(_bb.GetTop()) - 0.5)) / G) * G
NX = int(math.ceil((tomm(_bb.GetRight()) + 0.5 - X0) / G)) + 1
NY = int(math.ceil((((OY + _gy[1]) if _gy else (tomm(_bb.GetBottom()) + 0.5)) - Y0) / G)) + 1
NC = NX * NY
CLR, EDGE, HOLE, H2H, M = 0.1, 0.25, 0.2, 0.2, plan.get("margin", 0.02)
VD, VDR = 0.35, 0.15
if b.GetCopperLayerCount() == 4:
    LNAME = ["F.Cu", "In2.Cu", "B.Cu"]
    LID = [pcbnew.F_Cu, pcbnew.In2_Cu, pcbnew.B_Cu]
    ALL_CU = [pcbnew.F_Cu, pcbnew.In1_Cu, pcbnew.In2_Cu, pcbnew.B_Cu]
else:
    LNAME = ["F.Cu", "B.Cu"]
    LID = [pcbnew.F_Cu, pcbnew.B_Cu]
    ALL_CU = [pcbnew.F_Cu, pcbnew.B_Cu]
NL = len(LNAME)
print("layers", LNAME, "grid", NX, "x", NY, flush=True)
xs = X0 + np.arange(NX) * G
ys = Y0 + np.arange(NY) * G
WIDTHS = sorted(set([0.1, VD] + [float(o.get("w", plan.get("defaults", {}).get("w", 0.1)))
                                 for _, o in plan["order"]]))
RMAX = max(WIDTHS) / 2 + CLR + M + 0.01


def VP(x, y):
    return pcbnew.VECTOR2I(int(round(float(x) * 1e6)), int(round(float(y) * 1e6)))


def cell(x, y):
    return int(round((x - X0) / G)), int(round((y - Y0) / G))


def win_cells(x0, y0, x1, y1, pad):
    i0, j0 = cell(x0 - pad, y0 - pad)
    i1, j1 = cell(x1 + pad, y1 + pad)
    return max(i0, 0), max(j0, 0), min(i1 + 1, NX), min(j1 + 1, NY)


def seg_dist(X, Y, x0, y0, x1, y1):
    dx, dy = x1 - x0, y1 - y0
    L2 = dx * dx + dy * dy
    t = np.clip(((X - x0) * dx + (Y - y0) * dy) / L2, 0, 1) if L2 > 0 else 0.0
    return np.hypot(X - x0 - t * dx, Y - y0 - t * dy)


def poly_dist(X, Y, pts):
    """distance from each (X, Y) to a closed polygon (0 inside)."""
    d = np.full(X.shape, 1e9)
    inside = np.zeros(X.shape, bool)
    n = len(pts)
    for k in range(n):
        x0, y0 = pts[k]
        x1, y1 = pts[(k + 1) % n]
        d = np.minimum(d, seg_dist(X, Y, x0, y0, x1, y1))
        if y0 != y1:
            cond = ((y0 > Y) != (y1 > Y)) & (X < (x1 - x0) * (Y - y0) / (y1 - y0) + x0)
            inside ^= cond
    d[inside] = 0.0
    return d


blk = {w: np.full((NL, NY, NX), -1, np.int32) for w in WIDTHS}   # net code blocking a centreline of width w


def mark(li, net, i0, j0, i1, j1, D, extra):
    """mark cells whose distance D (to an item of `net` on layer li) is within each class's reach; extra = the
    item's own half-width already included in D (0 for pads / polygons)."""
    for w in WIDTHS:
        sub = blk[w][li, j0:j1, i0:i1]
        hit = D <= w / 2 + CLR + M - extra
        cur = sub[hit]
        sub[hit] = np.where((cur == -1) | (cur == net), net, -2)


def add_poly(li, net, pts):
    xa = [p[0] for p in pts]
    ya = [p[1] for p in pts]
    i0, j0, i1, j1 = win_cells(min(xa), min(ya), max(xa), max(ya), RMAX)
    if i0 >= i1 or j0 >= j1:
        return
    X, Y = np.meshgrid(xs[i0:i1], ys[j0:j1])
    mark(li, net, i0, j0, i1, j1, poly_dist(X, Y, pts), 0.0)


def add_seg(li, net, x0, y0, x1, y1, w):
    i0, j0, i1, j1 = win_cells(min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1), RMAX + w / 2)
    X, Y = np.meshgrid(xs[i0:i1], ys[j0:j1])
    mark(li, net, i0, j0, i1, j1, seg_dist(X, Y, x0, y0, x1, y1) - w / 2, 0.0)


def add_via(net, x, y, d=VD):
    for li in range(NL):
        add_seg(li, net, x, y, x, y, d)


# ---- static obstacles ----
outline = pcbnew.SHAPE_POLY_SET()
b.GetBoardPolygonOutlines(outline)
ol = outline.Outline(0)
opts_ = [(tomm(ol.CPoint(k).x), tomm(ol.CPoint(k).y)) for k in range(ol.PointCount())]
XX, YY = np.meshgrid(xs, ys)
edge_d = poly_dist(XX, YY, opts_)            # 0 inside... we need distance to the edge for inside cells too
ins = edge_d == 0
dist_edge = np.full(XX.shape, 1e9)
n_ = len(opts_)
for k in range(n_):
    x0, y0 = opts_[k]
    x1, y1 = opts_[(k + 1) % n_]
    dist_edge = np.minimum(dist_edge, seg_dist(XX, YY, x0, y0, x1, y1))
keep = np.zeros((NY, NX), bool)
keep_d = np.full((NY, NX), 1e9)     # tracks: areas that forbid them, and the antenna's
keepv_d = np.full((NY, NX), 1e9)    # vias: areas that forbid them
for z in b.Zones():
    if z.GetIsRuleArea():
        zo = z.Outline().Outline(0)
        zp = [(tomm(zo.CPoint(k).x), tomm(zo.CPoint(k).y)) for k in range(zo.PointCount())]
        d_ = poly_dist(XX, YY, zp)
        if z.GetDoNotAllowTracks() or z.GetZoneName() == "antenna":
            keep_d = np.minimum(keep_d, d_)
        if z.GetDoNotAllowVias():
            keepv_d = np.minimum(keepv_d, d_)
npth_d = np.full((NY, NX), 1e9)
hole_list = []
for fp in b.GetFootprints():
    for p in fp.Pads():
        if p.GetDrillSize().x > 0:
            c = p.GetPosition()
            r = tomm(max(p.GetDrillSize().x, p.GetDrillSize().y)) / 2
            # plan "pth_h2h": a via's hole keeps this from a plated pad's hole (JLCPCB: 0.45) instead of H2H
            hole_list.append((tomm(c.x), tomm(c.y), r + (max(0.0, plan.get("pth_h2h", H2H) - H2H) if p.GetAttribute() == pcbnew.PAD_ATTRIB_PTH else 0.0)))
            if p.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH:
                npth_d = np.minimum(npth_d, np.hypot(XX - tomm(c.x), YY - tomm(c.y)) - r)
WARM = plan.get("warm")   # a dumproutes.py JSON: a routed start, ripped like any other routing
for t in b.GetTracks():
    if t.Type() == pcbnew.PCB_VIA_T:
        c = t.GetPosition()
        hole_list.append((tomm(c.x), tomm(c.y), tomm(t.GetDrillValue()) / 2))
static = {}
for w in WIDTHS:
    static[w] = (~ins) | (dist_edge < w / 2 + EDGE + M) | (npth_d < w / 2 + HOLE + M) | (keep_d < w / 2 + M)
novia = np.zeros((NY, NX), bool)
for fp in b.GetFootprints():
    fp.BuildCourtyardCaches()
    if fp.GetReference() in ("U1", "J3"):
        continue
    if fp.GetReference() == "J1":
        jb = plan.get("j1_body", [10.4, -4.6, 19.5, 4.6])
        novia |= (XX >= OX + jb[0]) & (XX <= OX + jb[2]) & (YY >= OY + jb[1]) & (YY <= OY + jb[3])
        continue
    cy = fp.GetCourtyard(pcbnew.F_CrtYd)
    if cy.OutlineCount():
        co = cy.Outline(0)
        cp = [(tomm(co.CPoint(k).x), tomm(co.CPoint(k).y)) for k in range(co.PointCount())]
        novia |= poly_dist(XX, YY, cp) == 0
hole_d = np.full((NY, NX), 1e9)


def add_hole(x, y, r):
    global hole_d
    i0, j0, i1, j1 = win_cells(x, y, x, y, r + 0.6)
    X, Y = np.meshgrid(xs[i0:i1], ys[j0:j1])
    hole_d[j0:j1, i0:i1] = np.minimum(hole_d[j0:j1, i0:i1], np.hypot(X - x, Y - y) - r)


for (x, y, r) in hole_list:
    add_hole(x, y, r)
pad_any = np.zeros((NY, NX), bool)           # cells where a via centre would come within 0.1 of any pad

# ---- fixed copper ----
pad_polys = []
for fp in b.GetFootprints():
    for p in fp.Pads():
        if p.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH:
            continue
        for li, L in enumerate(LID):
            if not p.IsOnLayer(L):
                continue
            ps = pcbnew.SHAPE_POLY_SET()
            p.TransformShapeToPolygon(ps, L, 0, mm(0.002), pcbnew.ERROR_OUTSIDE)
            o = ps.Outline(0)
            pts = [(tomm(o.CPoint(k).x), tomm(o.CPoint(k).y)) for k in range(o.PointCount())]
            add_poly(li, p.GetNetCode(), pts)
            pad_polys.append(pts)
for pts in pad_polys:
    xa = [q[0] for q in pts]
    ya = [q[1] for q in pts]
    i0, j0, i1, j1 = win_cells(min(xa), min(ya), max(xa), max(ya), 0.5)
    X, Y = np.meshgrid(xs[i0:i1], ys[j0:j1])
    pad_any[j0:j1, i0:i1] |= poly_dist(X, Y, pts) < VD / 2 + CLR + M
for t in b.GetTracks():
    if t.Type() == pcbnew.PCB_VIA_T:
        c = t.GetPosition()
        add_via(t.GetNetCode(), tomm(c.x), tomm(c.y), tomm(t.GetWidth(pcbnew.F_Cu)))
    elif t.GetLayer() in LID:
        s, e = t.GetStart(), t.GetEnd()
        add_seg(LID.index(t.GetLayer()), t.GetNetCode(), tomm(s.x), tomm(s.y), tomm(e.x), tomm(e.y), tomm(t.GetWidth()))


def via_static():
    return (pad_any | (hole_d < VDR / 2 + H2H + M) | (~ins) | (dist_edge < VD / 2 + EDGE + M)
            | (npth_d < VD / 2 + HOLE + M) | (keepv_d < VD / 2 + M) | (keep_d < VD / 2 + M) | novia)


# ---- nets ----
def net_items(code):
    items = []
    for fp in b.GetFootprints():
        for p in fp.Pads():
            if p.GetNetCode() == code:
                items.append(p)
    for t in b.GetTracks():
        if t.GetNetCode() == code:
            items.append(t)
    return items


def item_layers(it):
    if it.Type() == pcbnew.PCB_VIA_T:
        return ALL_CU
    if it.Type() == pcbnew.PCB_PAD_T:
        return [L for L in ALL_CU if it.IsOnLayer(L)]
    return [it.GetLayer()]


def components(code):
    items = net_items(code)
    n = len(items)
    par = list(range(n))

    def f(a):
        while par[a] != a:
            par[a] = par[par[a]]
            a = par[a]
        return a
    lay = [set(item_layers(it)) for it in items]
    for a in range(n):
        for c in range(a + 1, n):
            if f(a) == f(c):
                continue
            for L in lay[a] & lay[c]:
                if items[a].GetEffectiveShape(L).Collide(items[c].GetEffectiveShape(L), 0):
                    par[f(a)] = f(c)
                    break
    groups = {}
    for a in range(n):
        groups.setdefault(f(a), []).append(items[a])
    return list(groups.values())


def comp_cells(comp, w):
    """cells where a track end of width w lies wholly on this component's copper (pads: the disc of radius w/2
    inside the pad; tracks: on the centreline; vias: within the via less w/2)."""
    cells = set()
    r = w / 2
    ring = [(0, 0), (r, 0), (-r, 0), (0, r), (0, -r), (0.7071 * r, 0.7071 * r), (-0.7071 * r, 0.7071 * r),
            (0.7071 * r, -0.7071 * r), (-0.7071 * r, -0.7071 * r)]
    for it in comp:
        for li, L in enumerate(LID):
            if L not in item_layers(it):
                continue
            bb = it.GetBoundingBox()
            i0, j0, i1, j1 = win_cells(tomm(bb.GetLeft()), tomm(bb.GetTop()), tomm(bb.GetRight()),
                                       tomm(bb.GetBottom()), G)
            if it.Type() == pcbnew.PCB_PAD_T:
                sh = it.GetEffectiveShape(L)
                for j in range(j0, j1):
                    for i in range(i0, i1):
                        if all(sh.Collide(VP(xs[i] + dx, ys[j] + dy), 0) for dx, dy in ring):
                            cells.add(li * NC + j * NX + i)
            elif it.Type() == pcbnew.PCB_VIA_T:
                c = it.GetPosition()
                cx, cy, rr = tomm(c.x), tomm(c.y), tomm(it.GetWidth(pcbnew.F_Cu)) / 2 - r
                for j in range(j0, j1):
                    for i in range(i0, i1):
                        if math.hypot(xs[i] - cx, ys[j] - cy) <= max(rr, 0.03):
                            cells.add(li * NC + j * NX + i)
            else:
                s_, e_ = it.GetStart(), it.GetEnd()
                X, Y = np.meshgrid(xs[i0:i1], ys[j0:j1])
                d = seg_dist(X, Y, tomm(s_.x), tomm(s_.y), tomm(e_.x), tomm(e_.y))
                for (jj, ii) in zip(*np.nonzero(d <= 0.026)):
                    cells.add(li * NC + (j0 + jj) * NX + (i0 + ii))
    return cells


def zone_mask(r):
    x0, y0, x1, y1 = r
    i0, j0, i1, j1 = win_cells(OX + min(x0, x1), OY + min(y0, y1), OX + max(x0, x1), OY + max(y0, y1), 0)
    m = np.zeros((NY, NX), bool)
    m[j0:j1, i0:i1] = True
    return m


OUTBUF = (ctypes.c_int * 400000)()
VSTAT = via_static()


# ---------------------------------------------------------------------------------------------------------------
# negotiated rip-up and reroute (route20). A net that finds no path is searched again with the other routed nets as
# a cost instead of a wall; the nets on that path are ripped up, the failed net is routed, the ripped nets go back
# into the queue. The cells two nets fought over get a history cost, so the next round spreads out.
# Terminals too small for the net's width (a 0.25 ball for the 0.3 VBUS) are joined with a 0.1 neck.
BLK_FIXED = {w: a.copy() for w, a in blk.items()}
HOLE_FIXED = hole_d.copy()
HIST = np.zeros((NL, NY, NX), np.float32)
VHIST = np.zeros((NY, NX), np.float32)
HINC = plan.get("hist_inc", 1.0)
NECK = plan.get("neck", 0.1)
SOFT = plan.get("soft_pen", 30.0)
REACH = RMAX + max(max(WIDTHS), VD) / 2 + G
_rng = np.random.default_rng(plan.get("seed", 0))
NOISE = (1.0 + plan.get("noise", 0.0) * (_rng.random((NL, NY, NX), dtype=np.float32) - 0.5)).astype(np.float32)
routed = {}          # name -> dict(code, segs [(li, x0, y0, x1, y1, w)], vias [(x, y)], items [board objects])
ripped = {}
OPTS = {}
for name_, opts_n in plan["order"]:
    o_ = dict(plan.get("defaults", {}))
    o_.update(opts_n)
    OPTS[name_] = o_
ORDER = [n for n, _ in plan["order"]]
if WARM:
    for d_ in json.load(open(WARM)):
        ni_ = b.FindNet(d_["net"])
        code_ = ni_.GetNetCode()
        r = routed.setdefault(d_["net"], dict(code=code_, segs=[], vias=[], items=[]))
        if d_.get("via"):
            v = pcbnew.PCB_VIA(b)
            v.SetPosition(VP(d_["x"], d_["y"]))
            v.SetViaType(pcbnew.VIATYPE_THROUGH)
            v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
            for L in ALL_CU:
                v.SetWidth(L, mm(VD))
            v.SetDrill(mm(VDR))
            v.SetNet(ni_)
            b.Add(v)
            r["items"].append(v)
            r["vias"].append((d_["x"], d_["y"]))
            add_via(code_, d_["x"], d_["y"])
            add_hole(d_["x"], d_["y"], VDR / 2)
        else:
            li_ = LNAME.index(d_["layer"])
            t = pcbnew.PCB_TRACK(b)
            t.SetStart(VP(d_["x0"], d_["y0"]))
            t.SetEnd(VP(d_["x1"], d_["y1"]))
            t.SetWidth(mm(d_["w"]))
            t.SetLayer(LID[li_])
            t.SetNet(ni_)
            b.Add(t)
            r["items"].append(t)
            r["segs"].append((li_, d_["x0"], d_["y0"], d_["x1"], d_["y1"], d_["w"]))
            add_seg(li_, code_, d_["x0"], d_["y0"], d_["x1"], d_["y1"], d_["w"])
    VSTAT = via_static()
    print("warm start:", len(routed), "nets", flush=True)


def rebuild_region(reg):
    """reset the rasters inside reg (board mm, grown by the marking reach) to the fixed copper, then re-mark every
    routed item that reaches into it (marks are idempotent outside the region)."""
    global VSTAT
    i0, j0, i1, j1 = win_cells(reg[0], reg[1], reg[2], reg[3], REACH)
    for w in WIDTHS:
        blk[w][:, j0:j1, i0:i1] = BLK_FIXED[w][:, j0:j1, i0:i1]
    hole_d[j0:j1, i0:i1] = HOLE_FIXED[j0:j1, i0:i1]
    rx0, ry0, rx1, ry1 = xs[i0] - REACH, ys[j0] - REACH, xs[i1 - 1] + REACH, ys[j1 - 1] + REACH
    for r in routed.values():
        for (li, a0, b0, a1, b1, w) in r["segs"]:
            if max(a0, a1) < rx0 or min(a0, a1) > rx1 or max(b0, b1) < ry0 or min(b0, b1) > ry1:
                continue
            add_seg(li, r["code"], a0, b0, a1, b1, w)
        for (vx, vy) in r["vias"]:
            if rx0 <= vx <= rx1 and ry0 <= vy <= ry1:
                add_via(r["code"], vx, vy)
                add_hole(vx, vy, VDR / 2)
    VSTAT = via_static()


def path_geometry(path):
    runs, vias_ = [], []
    run = [path[0]]
    for a, c in zip(path, path[1:]):
        if a // NC != c // NC:
            runs.append(run)
            vias_.append(a % NC)
            run = [c]
        else:
            run.append(c)
    runs.append(run)
    segs = []
    for run in runs:
        if len(run) < 2:
            continue
        pts = [run[0]]
        for k in range(1, len(run) - 1):
            p, q, r = run[k - 1] % NC, run[k] % NC, run[k + 1] % NC
            if (q % NX - p % NX, q // NX - p // NX) != (r % NX - q % NX, r // NX - q // NX):
                pts.append(run[k])
        pts.append(run[-1])
        li = run[0] // NC
        for p, q in zip(pts, pts[1:]):
            p, q = p % NC, q % NC
            segs.append((li, float(xs[p % NX]), float(ys[p // NX]), float(xs[q % NX]), float(ys[q // NX])))
    return segs, [(float(xs[fl % NX]), float(ys[fl // NX])) for fl in vias_]


def commit(name, code, w, path, netinfo=None):
    global VSTAT
    netinfo = netinfo or b.FindNet(name)
    segs, vias_ = path_geometry(path)
    r = routed.setdefault(name, dict(code=code, segs=[], vias=[], items=[]))
    for (li, x0, y0, x1, y1) in segs:
        t = pcbnew.PCB_TRACK(b)
        t.SetStart(VP(x0, y0))
        t.SetEnd(VP(x1, y1))
        t.SetWidth(mm(w))
        t.SetLayer(LID[li])
        t.SetNet(netinfo)
        b.Add(t)
        r["items"].append(t)
        r["segs"].append((li, x0, y0, x1, y1, w))
        add_seg(li, code, x0, y0, x1, y1, w)
    for (x, y) in vias_:
        v = pcbnew.PCB_VIA(b)
        v.SetPosition(VP(x, y))
        v.SetViaType(pcbnew.VIATYPE_THROUGH)
        v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
        for L in ALL_CU:
            v.SetWidth(L, mm(VD))
        v.SetDrill(mm(VDR))
        v.SetNet(netinfo)
        b.Add(v)
        r["items"].append(v)
        r["vias"].append((x, y))
        add_via(code, x, y)
        add_hole(x, y, VDR / 2)
    if vias_:
        VSTAT = via_static()
    return len(segs), len(vias_)


GRAVE = []


def rip(names):
    reg = [1e9, 1e9, -1e9, -1e9]
    for name in names:
        r = routed.pop(name)
        for it in r["items"]:
            b.Remove(it)
            GRAVE.append(it)   # keep removed items referenced (post_a17 broke when their wrappers were freed mid-run)
        for (li, a0, b0, a1, b1, w) in r["segs"]:
            reg = [min(reg[0], a0, a1), min(reg[1], b0, b1), max(reg[2], a0, a1), max(reg[3], b0, b1)]
        for (vx, vy) in r["vias"]:
            reg = [min(reg[0], vx), min(reg[1], vy), max(reg[2], vx), max(reg[3], vy)]
        ripped[name] = ripped.get(name, 0) + 1
    if reg[0] < 1e8:
        rebuild_region(reg)


def via_static_fixed():
    return (pad_any | (HOLE_FIXED < VDR / 2 + H2H + M) | (~ins) | (dist_edge < VD / 2 + EDGE + M)
            | (npth_d < VD / 2 + HOLE + M) | (keepv_d < VD / 2 + M) | (keep_d < VD / 2 + M) | novia)


def maps(code, w, o, comps, soft):
    B = blk[w]
    if soft:
        BF = BLK_FIXED[w]
        hard = ((BF != -1) & (BF != code)) | static[w][None]
        other = ((B != -1) & (B != code)) & ~hard
    else:
        hard = ((B != -1) & (B != code)) | static[w][None]
        other = None
    term = np.zeros(NL * NC, bool)
    for comp in comps:
        term[list(comp)] = True
    term = term.reshape(NL, NY, NX)
    for z in plan.get("keep", []) + o.get("zones", []):
        if z.get("block"):
            zm = zone_mask(z["r"])
            for L in z.get("layers", LNAME):
                if L not in LNAME:
                    continue
                li = LNAME.index(L)
                hard[li] |= zm & ~term[li]
    for L in plan.get("block_layers", []):
        if L in LNAME:
            hard[LNAME.index(L)] = True
    lf = np.array([o.get("cost", {}).get(L, 1.0) for L in LNAME], np.float32)
    cost = np.empty((NL, NY, NX), np.float32)
    cost[...] = lf[:, None, None]
    for z in o.get("zones", []):
        if not z.get("block"):
            zm = zone_mask(z["r"])
            for L in z.get("layers", LNAME):
                if L in LNAME:
                    cost[LNAME.index(L)][zm] *= z.get("mul", 1.0)
    cost *= NOISE
    cost += HIST
    if soft:
        cost[other] += SOFT
    cost[hard] = -1.0
    BV = blk[VD]
    if soft:
        BVF = BLK_FIXED[VD]
        vh = ((BVF != -1) & (BVF != code)).any(axis=0) | via_static_fixed()
        vother = ((BV != -1) & (BV != code)).any(axis=0) & ~vh
    else:
        vh = ((BV != -1) & (BV != code)).any(axis=0) | VSTAT
    for z in o.get("vzones", []):
        vh |= zone_mask(z["r"])
    vcost = np.full((NY, NX), o.get("via", 0.8) / G, np.float32) + VHIST
    if soft:
        vcost[vother] += SOFT * 8
    vcost[vh] = -1.0
    return hard, cost, vcost, lf, other


def search(comps, cost, vcost, lf, o):
    comps = sorted(comps, key=len, reverse=True)
    src = np.zeros(NL * NC, np.uint8)
    dst = np.zeros(NL * NC, np.uint8)
    src[list(comps[0])] = 1
    rest = set().union(*comps[1:])
    dst[list(rest)] = 1
    pts = np.fromiter(comps[0] | rest, np.int64) % NC
    ii, jj = pts % NX, pts // NX
    mg = int(o.get("win", 3.0) / G)
    for m_ in (mg, 3 * mg, 10 ** 6):
        win = (max(int(ii.min()) - m_, 0), max(int(jj.min()) - m_, 0), min(int(ii.max()) + m_ + 1, NX),
               min(int(jj.max()) + m_ + 1, NY))
        k = lib.astar(NL, NX, NY, cost.reshape(-1).ctypes.data_as(P_F), vcost.reshape(-1).ctypes.data_as(P_F),
                      ctypes.c_float(o.get("b45", 0.15) / G), ctypes.c_float(o.get("b90", 0.6) / G),
                      ctypes.c_float(float(lf.min())), src.ctypes.data_as(P_U8), dst.ctypes.data_as(P_U8),
                      win[0], win[1], win[2], win[3], OUTBUF, len(OUTBUF))
        if k > 0:
            return list(OUTBUF[:k])
    return None


def pt_seg(px, py, x0, y0, x1, y1):
    dx, dy = x1 - x0, y1 - y0
    L2 = dx * dx + dy * dy
    t = 0.0 if L2 == 0 else max(0.0, min(1.0, ((px - x0) * dx + (py - y0) * dy) / L2))
    return math.hypot(px - x0 - t * dx, py - y0 - t * dy)


def seg_seg(x0, y0, x1, y1, a0, b0, a1, b1):
    def ccw(ax, ay, bx, by, cx, cy):
        return (cx - ax) * (by - ay) - (bx - ax) * (cy - ay)
    d1 = ccw(a0, b0, a1, b1, x0, y0)
    d2 = ccw(a0, b0, a1, b1, x1, y1)
    d3 = ccw(x0, y0, x1, y1, a0, b0)
    d4 = ccw(x0, y0, x1, y1, a1, b1)
    if (d1 > 0) != (d2 > 0) and (d3 > 0) != (d4 > 0) and d1 != 0 and d2 != 0:
        return 0.0
    return min(pt_seg(x0, y0, a0, b0, a1, b1), pt_seg(x1, y1, a0, b0, a1, b1),
               pt_seg(a0, b0, x0, y0, x1, y1), pt_seg(a1, b1, x0, y0, x1, y1))


def blockers(code, w, path):
    segs, vias_ = path_geometry(path)
    out = set()
    for name, r in routed.items():
        if r["code"] == code:
            continue
        hit = False
        for (li, x0, y0, x1, y1) in segs:
            for (lj, a0, b0, a1, b1, wr) in r["segs"]:
                if lj == li and seg_seg(x0, y0, x1, y1, a0, b0, a1, b1) < w / 2 + wr / 2 + CLR + M:
                    hit = True
                    break
            if not hit:
                for (vx, vy) in r["vias"]:
                    if pt_seg(vx, vy, x0, y0, x1, y1) < w / 2 + VD / 2 + CLR + M:
                        hit = True
                        break
            if hit:
                break
        if not hit:
            for (x, y) in vias_:
                for (lj, a0, b0, a1, b1, wr) in r["segs"]:
                    if pt_seg(x, y, a0, b0, a1, b1) < VD / 2 + wr / 2 + CLR + M:
                        hit = True
                        break
                for (vx, vy) in r["vias"]:
                    if math.hypot(x - vx, y - vy) < max(VD + CLR + M, VDR + H2H + M):
                        hit = True
                if hit:
                    break
        if hit:
            out.add(name)
    return out


def add_hist(path, other, w):
    """history cost on the cells of a soft path that ran through another net's copper."""
    for c in path:
        li, cc = divmod(c, NC)
        j, i = divmod(cc, NX)
        if other[li, j, i]:
            HIST[li, max(j - 1, 0):j + 2, max(i - 1, 0):i + 2] += HINC
    for a, c in zip(path, path[1:]):
        if a // NC != c // NC:
            j, i = divmod(a % NC, NX)
            VHIST[max(j - 1, 0):j + 2, max(i - 1, 0):i + 2] += HINC * 4


GNDNET = b.FindNet("GND")


def find_pad(tag):
    ref, num = tag.split(".")
    for fp in b.GetFootprints():
        if fp.GetReference() == ref:
            for p in fp.Pads():
                if p.GetNumber() == num:
                    return p
    raise KeyError(tag)


def route_gnd(name):
    """GND:<ref>.<pad>: a stub from the pad to a new via (on to the In1 plane) or to an existing GND via."""
    o = OPTS[name]
    pad = find_pad(name[4:])
    code = GNDNET.GetNetCode()
    for w in (float(o.get("w", 0.2)), NECK):
        src = comp_cells([pad], w)
        if src:
            break
    if not src:
        return False, "a terminal takes no track end", set()
    pc = pad.GetPosition()
    px, py = tomm(pc.x), tomm(pc.y)
    gv = [t for t in b.GetTracks() if t.Type() == pcbnew.PCB_VIA_T and t.GetNetCode() == code]
    for soft in (False, True):
        hard, cost, vcost, lf, other = maps(code, w, o, [src], soft)
        hflat = hard.reshape(-1)
        s2 = {c for c in src if not hflat[c]}
        if not s2:
            return False, "terminal walled in by fixed copper", set()
        for R in (2.0, 5.0):
            i0, j0, i1, j1 = win_cells(px - R, py - R, px + R, py + R, 0)
            dst = np.zeros((NL, NY, NX), bool)
            ok_v = vcost >= 0
            li2 = LNAME.index("In2.Cu") if "In2.Cu" in LNAME else LNAME.index("B.Cu")
            dst[li2, j0:j1, i0:i1] = ok_v[j0:j1, i0:i1] & ~hard[li2, j0:j1, i0:i1]
            for v in gv:
                c = v.GetPosition()
                vx, vy = tomm(c.x), tomm(c.y)
                if abs(vx - px) < R and abs(vy - py) < R:
                    for li in range(NL):
                        dst[li][cell_mask_disc(vx, vy, max(tomm(v.GetWidth(pcbnew.F_Cu)) / 2 - w / 2, 0.03))] = True
            dst &= ~hard
            sp = search_sd(s2, dst.reshape(-1), cost, vcost, lf, o, (i0, j0, i1, j1))
            if sp is not None:
                break
        if sp is None:
            continue
        if not soft:
            nt, nv = commit(name, code, w, sp, GNDNET)
            return True, "%dt%dv%s" % (nt, nv, "" if w == float(o.get("w", 0.2)) else "@%.2f" % w), set()
        add_hist(sp, other, w)
        return False, "blocked", blockers(code, w, sp)
    return False, "no path even through routed nets", set()


def cell_mask_disc(x, y, r):
    m = np.zeros((NY, NX), bool)
    i0, j0, i1, j1 = win_cells(x - r, y - r, x + r, y + r, G)
    X, Y = np.meshgrid(xs[i0:i1], ys[j0:j1])
    m[j0:j1, i0:i1] = np.hypot(X - x, Y - y) <= r
    return m


def search_sd(src_cells, dstflat, cost, vcost, lf, o, win):
    src = np.zeros(NL * NC, np.uint8)
    src[list(src_cells)] = 1
    dst = dstflat.astype(np.uint8)
    m_ = int(1.0 / G)
    i0, j0, i1, j1 = win
    w_ = (max(i0 - m_, 0), max(j0 - m_, 0), min(i1 + m_, NX), min(j1 + m_, NY))
    k = lib.astar(NL, NX, NY, cost.reshape(-1).ctypes.data_as(P_F), vcost.reshape(-1).ctypes.data_as(P_F),
                  ctypes.c_float(o.get("b45", 0.15) / G), ctypes.c_float(o.get("b90", 0.6) / G),
                  ctypes.c_float(float(lf.min())), src.ctypes.data_as(P_U8), dst.ctypes.data_as(P_U8),
                  w_[0], w_[1], w_[2], w_[3], OUTBUF, len(OUTBUF))
    return list(OUTBUF[:k]) if k > 0 else None


def route_net(name):
    """route the net's missing connections; returns (ok, message, blocking nets)."""
    if name.startswith("GND:"):
        return route_gnd(name)
    o = OPTS[name]
    code = b.FindNet(name).GetNetCode()
    w0 = float(o.get("w", 0.1))
    res = []
    while True:
        items = components(code)
        if len(items) <= 1:
            return True, " ".join(res) or "connected", set()
        cw = [comp_cells(c, w0) for c in items]
        if sum(1 for c in cw if c) >= 2:
            w, comps = w0, [c for c in cw if c]
        else:
            w, comps = min(NECK, w0), [comp_cells(c, min(NECK, w0)) for c in items]
            if any(not c for c in comps):
                return False, " ".join(res + ["a terminal takes no track end"]), set()
        hard, cost, vcost, lf, _ = maps(code, w, o, comps, False)
        hflat = hard.reshape(-1)
        comps2 = [{c for c in comp if not hflat[c]} for comp in comps]
        path = None if any(not c for c in comps2) else search(comps2, cost, vcost, lf, o)
        if path is None:
            hard, cost, vcost, lf, other = maps(code, w, o, comps, True)
            hflat = hard.reshape(-1)
            comps3 = [{c for c in comp if not hflat[c]} for comp in comps]
            if any(not c for c in comps3):
                return False, " ".join(res + ["terminal walled in by fixed copper"]), set()
            sp = search(comps3, cost, vcost, lf, o)
            if sp is None:
                return False, " ".join(res + ["no path even through routed nets"]), set()
            add_hist(sp, other, w)
            return False, " ".join(res + ["blocked"]), blockers(code, w, sp)
        nt, nv = commit(name, code, w, path)
        res.append("%dt%dv%s" % (nt, nv, "" if w == w0 else "@%.2f" % w))


t0 = time.time()
queue = list(ORDER)
failed = {}
steps = 0
MAXRIP = plan.get("max_rip", 12)
TMAX = plan.get("tmax", 1500)
passes = 0
while time.time() - t0 < TMAX and steps < plan.get("max_steps", 4000):
    if not queue:
        left = [n for n in ORDER if n in failed]
        if not left or passes >= plan.get("passes", 3):
            break
        passes += 1
        print("pass", passes, "retry", left, flush=True)
        queue = left
        failed.clear()
    steps += 1
    name = queue.pop(0)
    if b.FindNet(name) is None and not name.startswith("GND:"):
        print(name, "no net")
        continue
    ok, msg, by = route_net(name)
    if ok:
        failed.pop(name, None)
        print(steps, name, msg, flush=True)
        continue
    cand = [n for n in by if ripped.get(n, 0) < MAXRIP and not OPTS.get(n, {}).get("norip")]
    if not cand:
        failed[name] = msg
        print(steps, name, "FAILED:", msg, "by", sorted(by), flush=True)
        continue
    rip(cand)
    print(steps, name, "rips", sorted(cand), flush=True)
    queue = [name] + sorted(cand, key=ORDER.index) + [q for q in queue if q not in cand and q != name]

fails = []
for name in ORDER:
    if name.startswith("GND:"):
        if name not in routed:
            fails.append(name)
        continue
    ni = b.FindNet(name)
    if ni is not None and len(components(ni.GetNetCode())) > 1:
        fails.append(name)
pcbnew.SaveBoard(OUT, b)
print("saved", OUT, "steps", steps, "unrouted", len(fails), fails, "%.0fs" % (time.time() - t0), flush=True)
