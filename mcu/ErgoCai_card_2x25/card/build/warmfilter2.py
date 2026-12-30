# warmfilter2.py <board> <warm.json> <out.json> <drop nets> [trim x0,y0,x1,y1 (card mm) ...]: as r2/warmfilter.py, but a
# net whose old route no longer fits keeps the parts that still do: its items that cross the board's outline (or its
# edge clearance), touch another net's pad or fixed copper, put a via on its own pad or in a part's courtyard (the
# router's rule) are dropped, and then (such a net only) its items in a trim box, then every item no longer joined to one of its pads through the
# kept items. The router then joins what is left (each end's escape stays as round 3 had it). Nets named on the
# command line are dropped whole. Runs in kicad/kicad:9.0.2 (warm JSON in board mm, the card's origin at 100, 100).
import json, sys, math
import pcbnew

b = pcbnew.LoadBoard(sys.argv[1])
warm = json.load(open(sys.argv[2]))
drop = {n for n in sys.argv[4].split(',') if n}
trims = [tuple(float(v) + 100 for v in t.split(',')) for t in sys.argv[5:]]
mm = pcbnew.FromMM
CLR, EDGE, M = 0.1, 0.25, 0.005
VD = 0.35
outline = pcbnew.SHAPE_POLY_SET()
b.GetBoardPolygonOutlines(outline)
LID = {b.GetLayerName(L): L for L in (pcbnew.F_Cu, pcbnew.In1_Cu, pcbnew.In2_Cu, pcbnew.B_Cu)}
ALL = list(LID.values())


def poly_of(it, grow):
    ps = pcbnew.SHAPE_POLY_SET()
    if it.get('via'):
        sh = pcbnew.SHAPE_CIRCLE(pcbnew.VECTOR2I(mm(it['x']), mm(it['y'])), mm(VD / 2 + grow))
    else:
        sh = pcbnew.SHAPE_SEGMENT(pcbnew.VECTOR2I(mm(it['x0']), mm(it['y0'])), pcbnew.VECTOR2I(mm(it['x1']), mm(it['y1'])),
                                  mm(it['w'] + 2 * grow))
    sh.TransformToPolygon(ps, mm(0.002), pcbnew.ERROR_OUTSIDE)
    return ps


def meets(a, b_):
    x = pcbnew.SHAPE_POLY_SET(a)
    x.BooleanIntersection(b_)
    return x.OutlineCount() > 0


pads = []
for fp in b.GetFootprints():
    for p in fp.Pads():
        if p.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH:
            continue
        for L in ALL:
            if p.IsOnLayer(L):
                ps = pcbnew.SHAPE_POLY_SET()
                p.TransformShapeToPolygon(ps, L, 0, mm(0.002), pcbnew.ERROR_OUTSIDE)
                pads.append((L, p.GetNetname(), ps, '%s.%s' % (fp.GetReference(), p.GetNumber())))
fixed = []
for t in b.GetTracks():
    ps = pcbnew.SHAPE_POLY_SET()
    if t.Type() == pcbnew.PCB_VIA_T:
        sh, ls = pcbnew.SHAPE_CIRCLE(t.GetPosition(), t.GetWidth(pcbnew.F_Cu) // 2), ALL
    else:
        sh, ls = pcbnew.SHAPE_SEGMENT(t.GetStart(), t.GetEnd(), t.GetWidth()), [t.GetLayer()]
    sh.TransformToPolygon(ps, mm(0.002), pcbnew.ERROR_OUTSIDE)
    fixed.append((ls, t.GetNetname(), ps))
courts = []   # the router puts no via in a courtyard (U1 and J3 excepted) nor in J1's body box
for fp in b.GetFootprints():
    if fp.GetReference() in ('U1', 'J3', 'J1'):
        continue
    fp.BuildCourtyardCaches()
    cy = fp.GetCourtyard(pcbnew.F_CrtYd)
    if cy.OutlineCount():
        courts.append((fp.GetReference(), cy))


def bad(it):
    n = it['net']
    layers = ALL if it.get('via') else [LID[it['layer']]]
    x = pcbnew.SHAPE_POLY_SET(poly_of(it, EDGE + M))
    x.BooleanSubtract(outline)
    if x.OutlineCount() > 0:
        return 'edge'
    pc, p0 = poly_of(it, CLR + M), poly_of(it, 0)
    for (L, pn, ps, tag) in pads:
        if L not in layers:
            continue
        if pn != n and meets(pc, ps):
            return 'pad ' + tag
        if pn == n and it.get('via') and meets(p0, ps):
            return 'via on pad ' + tag
    for (ls, tn, ps) in fixed:
        if tn != n and any(L in ls for L in layers) and meets(pc, ps):
            return 'fixed copper of ' + tn
    if it.get('via'):
        for ref, cy in courts:   # as the router: the via's centre inside the courtyard
            if cy.Contains(pcbnew.VECTOR2I(mm(it['x']), mm(it['y']))):
                return 'via in %s courtyard' % ref
    return None


def trimmed(it):
    pts = [(it['x'], it['y'])] if it.get('via') else [(it['x0'], it['y0']), (it['x1'], it['y1'])]
    return any(x0 <= px <= x1 and y0 <= py <= y1 for (x0, y0, x1, y1) in trims for px, py in pts)


def touches_pad(it, n):
    layers = ALL if it.get('via') else [LID[it['layer']]]
    p0 = poly_of(it, 0)
    return any(pn == n and L in layers and meets(p0, ps) for (L, pn, ps, tag) in pads)


def joined(a, c):
    if a.get('via') and c.get('via'):
        return False
    if a.get('via') or c.get('via'):
        v, t = (a, c) if a.get('via') else (c, a)
        return any(math.hypot(v['x'] - px, v['y'] - py) < VD / 2 for px, py in ((t['x0'], t['y0']), (t['x1'], t['y1'])))
    if a['layer'] != c['layer']:
        return False
    return any(math.hypot(p[0] - q[0], p[1] - q[1]) < 0.01 for p in ((a['x0'], a['y0']), (a['x1'], a['y1']))
               for q in ((c['x0'], c['y0']), (c['x1'], c['y1'])))


by = {}
for it in warm:
    by.setdefault(it['net'], []).append(it)
kept, report = [], []
for n, items in by.items():
    if n in drop:
        report.append((n, 'dropped whole'))
        continue
    why = [bad(it) for it in items]
    if not any(why):
        kept += items
        continue
    why = [w or ('trim' if trimmed(it) else None) for it, w in zip(items, why)]   # trims: only for nets cut anyway
    ok = [it for it, w in zip(items, why) if not w]
    reach = [touches_pad(it, n) for it in ok]
    grow = True
    while grow:
        grow = False
        for i, it in enumerate(ok):
            if not reach[i] and any(reach[j] and joined(it, ok[j]) for j in range(len(ok))):
                reach[i] = grow = True
    part = [it for it, r in zip(ok, reach) if r]
    kept += part
    report.append((n, 'kept %d of %d (%s)' % (len(part), len(items), ', '.join(sorted(set(w for w in why if w))))))
json.dump(kept, open(sys.argv[3], 'w'))
print('kept', len(kept), 'of', len(warm), 'items;', len(report), 'nets cut')
for n, r in sorted(report):
    print(' ', n, r)
