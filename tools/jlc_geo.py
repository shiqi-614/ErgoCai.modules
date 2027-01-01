#!/usr/bin/env python3
# A board's smallest features, measured, against JLCPCB's rigid-PCB capabilities (jlcpcb.com/capabilities/
# pcb-capabilities as read on 2026-12-23; 1 oz copper, green mask): track widths, copper spacing (KiCad's DRC with
# probe rules, so the zones count), hole to copper, copper to the board's edge, vias, plated and non-plated holes and
# slots, rings, hole to hole, SMD pad sizes, solder mask dams between pads, and the silkscreen (line widths, text
# heights and strokes, and its gap to the pads' mask openings), the gap to the copper of other nets from each BGA pad
# (KiCad's BGA fabrication property) and from each mask opening larger than its pad, and whether the board needs ENIG
# (round SMD pads of 0.20-0.25 mm, which JLCPCB counts as BGA pads).
# Writes <out>.txt (the report: each smallest value against JLCPCB's minimum, what is under it, and what meets the
# minimum but not what JLCPCB recommends) and <out>.json (the same as data); the same board gives the same files.
# Exits 0 either way.
# Run it where KiCad 9's Python and kicad-cli are, e.g. the kicad/kicad:9.0.2 image, with the board's .kicad_pro
# beside it. tools/jlc_fab.py --geo runs it on the refilled board it plots.
# usage: python3 tools/jlc_geo.py <board.kicad_pcb> <out prefix>
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile

import pcbnew

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # kicad_silk.py, beside it (python3 -I leaves it out)
from kicad_silk import SILK, silk_items, openings, near, gap

mm = pcbnew.ToMM


def jlc(multi):
    """JLCPCB's numbers at 1 oz; _rec where it recommends more than the minimum"""
    return dict(
        track=0.09 if multi else 0.10, space=0.09 if multi else 0.10, pad_track=0.10, smd_pad_pad=0.15,
        via_hole=0.15, via_dia=0.25, via_ring=0.05, via_ring_rec=0.075, via_hole_pref=0.20,
        pth_ring=0.15 if multi else 0.18, pth_ring_rec=0.20 if multi else 0.25, drill_min=0.15, npth_min=0.50,
        plated_slot=0.35 if multi else 0.50, npth_slot=1.0, via_h2h=0.20, pad_h2h=0.45,
        via_hole_track=0.20, pth_track=0.28, pth_track_rec=0.35, npth_track=0.20, inner_via_cu=0.20, inner_pth_cu=0.30,
        edge=0.20, mask_bridge=0.10, smd_pad=0.25, silk_line=0.15, silk_text=1.0, silk_stroke=0.15, silk_pad=0.15,
        silk_ratio=6, bga_enig=(0.20, 0.25),
    )


# JLCPCB's soldermask expansion row: "Keep at least 0.09 mm clearance between soldermask openings and neighboring
# traces". Kept out of jlc(), whose numbers every report lists, so that the reports of boards with no opening larger
# than its pad stay as they were
MASK_TO_COPPER = 0.09


def sd(px, py, ax, ay, bx, by):
    dx, dy = bx - ax, by - ay
    L = dx * dx + dy * dy
    t = 0 if L == 0 else max(0, min(1, ((px - ax) * dx + (py - ay) * dy) / L))
    return math.hypot(px - ax - t * dx, py - ay - t * dy)


def segseg(a, b_, c, d):
    return min(sd(*a, *c, *d), sd(*b_, *c, *d), sd(*c, *a, *b_), sd(*d, *a, *b_))


def edges(ps):
    for i in range(ps.OutlineCount()):
        for ch in [ps.Outline(i)] + [ps.Hole(i, k) for k in range(ps.HoleCount(i))]:
            k = ch.PointCount()
            for j in range(k):
                P, Q = ch.CPoint(j), ch.CPoint((j + 1) % k)
                yield (mm(P.x), mm(P.y)), (mm(Q.x), mm(Q.y))


def polydist(p1, p2):
    e1, e2 = list(edges(p1)), list(edges(p2))
    return min(segseg(a, b_, c, d) for a, b_ in e1 for c, d in e2)


def where(x, y):
    return '(%.2f, %.2f)' % (x, y)


class Found:
    """what the checks find, in the order they find it: the smallest of each kind, where, and how many of it were
    measured (measured); what is under JLCPCB's minimum (under) and what meets it but not what JLCPCB recommends
    (below_rec), each (item, value, limit, where)"""

    def __init__(self):
        self.measured, self.under, self.below_rec = {}, [], []

    def note(self, key, val, what):
        res = self.measured
        if key not in res or val < res[key]['min']:
            res[key] = dict(min=round(val, 4), at=what, n=res.get(key, {}).get('n', 0))
        res[key]['n'] = res[key].get('n', 0) + 1


def check_tracks(b, J, found):
    """the tracks' widths"""
    for t in b.GetTracks():
        if t.Type() in (pcbnew.PCB_TRACE_T, pcbnew.PCB_ARC_T):
            L = b.GetLayerName(t.GetLayer())
            w = mm(t.GetWidth())
            found.note('track width ' + L, w, '%s %s' % (t.GetNetname(), where(mm(t.GetStart().x), mm(t.GetStart().y))))
            if w < J['track'] - 1e-6:
                found.under.append(('track width', w, J['track'], '%s on %s' % (t.GetNetname(), L)))


def check_vias(b, J, found):
    """the vias' holes, diameters and rings, by size; returns {(hole, diameter): count} and the vias' holes"""
    vias, holes = {}, []  # holes: (kind, name, A, B, r)
    for t in b.GetTracks():
        if t.Type() == pcbnew.PCB_VIA_T:
            h, d = mm(t.GetDrillValue()), mm(t.GetWidth(pcbnew.F_Cu))
            vias[(h, d)] = vias.get((h, d), 0) + 1
            x, y = mm(t.GetPosition().x), mm(t.GetPosition().y)
            holes.append(('via', 'via %s %s' % (t.GetNetname(), where(x, y)), (x, y), (x, y), h / 2))
    for (h, d), k in sorted(vias.items()):
        for item, v, lim in (('via hole', h, J['via_hole']), ('via diameter', d, J['via_dia']),
                             ('via ring', (d - h) / 2, J['via_ring'])):
            found.note(item, v, '%.3f/%.3f x%d' % (h, d, k))
            if v < lim - 1e-6:
                found.under.append((item, v, lim, '%.3f/%.3f mm via x%d' % (h, d, k)))
        if J['via_ring'] - 1e-6 <= (d - h) / 2 < J['via_ring_rec'] - 1e-6:
            found.below_rec.append(('via ring', (d - h) / 2, J['via_ring_rec'], '%.3f/%.3f mm via x%d' % (h, d, k)))
        if J['via_hole'] - 1e-6 <= h < J['via_hole_pref'] - 1e-6:
            found.below_rec.append(('via hole', h, J['via_hole_pref'], '%.3f/%.3f mm via x%d' % (h, d, k)))
    return vias, holes


def check_pads(b, J, found, holes):
    """the pads' holes, slots, rings and sizes, the holes appended to holes; returns the round SMD pads that need
    ENIG, {(ref, size): count}, and the pads whose gap to other nets' copper check_pad_copper measures"""
    bga, near_pads = {}, []
    for fp in b.GetFootprints():
        for p in fp.Pads():
            nm = '%s.%s' % (fp.GetReference(), p.GetNumber())
            attr = p.GetAttribute()
            if attr in (pcbnew.PAD_ATTRIB_PTH, pcbnew.PAD_ATTRIB_NPTH):
                hs = p.GetEffectiveHoleShape()
                s = hs.GetSeg()
                kind = 'pth' if attr == pcbnew.PAD_ATTRIB_PTH else 'npth'
                holes.append((kind, nm, (mm(s.A.x), mm(s.A.y)), (mm(s.B.x), mm(s.B.y)), mm(hs.GetWidth()) / 2))
                dx, dy = mm(p.GetDrillSize().x), mm(p.GetDrillSize().y)
                slot = abs(dx - dy) > 1e-6
                if kind == 'pth':
                    found.note('PTH hole', min(dx, dy), nm)
                    if slot:
                        found.note('plated slot width', min(dx, dy), nm)
                        if min(dx, dy) < J['plated_slot'] - 1e-6:
                            found.under.append(('plated slot width', min(dx, dy), J['plated_slot'], nm))
                        if max(dx, dy) < 2 * min(dx, dy) - 1e-6:
                            found.under.append(('plated slot length / width (>= 2)', max(dx, dy) / min(dx, dy), 2.0,
                                                nm))
                    for L in (pcbnew.F_Cu, pcbnew.B_Cu):  # the ring on each outer layer the pad is on
                        if not p.IsOnLayer(L):
                            continue
                        sx, sy = mm(p.GetSize(L).x), mm(p.GetSize(L).y)
                        ring = (min(sx, sy) - min(dx, dy)) / 2 if slot or abs(sx - sy) > 1e-6 else (sx - dx) / 2
                        found.note('PTH ring', ring, '%s %s' % (nm, b.GetLayerName(L)))
                        if ring < J['pth_ring'] - 1e-6:
                            found.under.append(('PTH ring', ring, J['pth_ring'], '%s on %s' % (nm, b.GetLayerName(L))))
                        elif ring < J['pth_ring_rec'] - 1e-6:
                            found.below_rec.append(('PTH ring', ring, J['pth_ring_rec'],
                                                    '%s on %s' % (nm, b.GetLayerName(L))))
                else:
                    found.note('NPTH hole', min(dx, dy), nm)
                    if min(dx, dy) < J['npth_min'] - 1e-6:
                        found.under.append(('NPTH hole', min(dx, dy), J['npth_min'], nm))
                    if slot and min(dx, dy) < J['npth_slot'] - 1e-6:
                        found.under.append(('non-plated slot width', min(dx, dy), J['npth_slot'], nm))
            elif attr == pcbnew.PAD_ATTRIB_SMD:
                for L in (pcbnew.F_Cu, pcbnew.B_Cu):
                    if p.IsOnLayer(L):
                        sx, sy = mm(p.GetSize(L).x), mm(p.GetSize(L).y)
                        found.note('SMD pad, smaller side', min(sx, sy), nm)
                        if min(sx, sy) < J['smd_pad'] - 1e-6:
                            found.under.append(('SMD pad size', min(sx, sy), J['smd_pad'], nm))
                        lo, hi = J['bga_enig']
                        if p.GetShape(L) == pcbnew.PAD_SHAPE_CIRCLE and lo - 1e-6 <= sx <= hi + 1e-6:
                            key = (fp.GetReference(), round(sx, 3))
                            bga[key] = bga.get(key, 0) + 1
                        if p.GetProperty() == pcbnew.PAD_PROP_BGA:
                            found.note('BGA pad, smaller side', min(sx, sy), nm)
            is_bga = attr == pcbnew.PAD_ATTRIB_SMD and p.GetProperty() == pcbnew.PAD_PROP_BGA
            for L, M in ((pcbnew.F_Cu, pcbnew.F_Mask), (pcbnew.B_Cu, pcbnew.B_Mask)):
                ex = mm(p.GetSolderMaskExpansion(M)) if p.IsOnLayer(M) else 0
                if p.IsOnLayer(L) and (is_bga or ex > 1e-6):
                    near_pads.append((nm, p, L, is_bga, ex))
    return bga, near_pads


# pads to the copper of other nets on their layer (tracks, vias, pads, zones' fills), to 1 um:
# - BGA pads: JLCPCB's "BGA pad to trace clearance >= 0.1 mm", its pad to track minimum (the 0.09 it allows on
#   multilayer boards is not used);
# - pads whose mask opening is larger than their copper: MASK_TO_COPPER. An opening grown by e is e nearer than the
#   pad: KiCad plots it with its corners rounded by e, as the mask dams below take it
def check_pad_copper(b, J, found, near_pads):
    for nm, p, L, is_bga, ex in near_pads:
        cu = [(t.GetEffectiveShape(L), t.GetBoundingBox(), '%s [%s]' % ('Via' if t.Type() == pcbnew.PCB_VIA_T else
                                                                          'Track', t.GetNetname()))
              for t in b.GetTracks() if t.IsOnLayer(L) and t.GetNetCode() != p.GetNetCode()]
        cu += [(q.GetEffectiveShape(L), q.GetBoundingBox(), 'Pad %s.%s [%s]' % (f.GetReference(), q.GetNumber(),
                                                                             q.GetNetname()))
               for f in b.GetFootprints() for q in f.Pads() if q.IsOnLayer(L) and q.GetNetCode() != p.GetNetCode()]
        cu += [(z.GetFilledPolysList(L), z.GetBoundingBox(), 'Zone [%s]' % z.GetNetname()) for z in b.Zones()
               if not z.GetIsRuleArea() and z.IsOnLayer(L) and z.GetNetCode() != p.GetNetCode()]
        g, name = gap(p.GetEffectiveShape(L), near(p, cu, pcbnew.FromMM(1.0)))
        if g is None:
            continue
        what = '%s [%s] / %s on %s' % (nm, p.GetNetname(), name, b.GetLayerName(L))
        if is_bga:
            found.note('BGA pad to copper of another net', g, what)
            if g < J['pad_track'] - 0.0005:
                found.under.append(('BGA pad to copper of another net', g, J['pad_track'], what))
        if ex > 1e-6:
            what = '%s, the opening %.3f mm over the pad' % (what, ex)
            found.note('mask opening to copper of another net', g - ex, what)
            if g - ex < MASK_TO_COPPER - 0.0005:
                found.under.append(('mask opening to copper of another net', g - ex, MASK_TO_COPPER, what))


def check_holes(J, found, holes):
    """hole to hole, edge to edge"""
    for i in range(len(holes)):
        ki, ni, Ai, Bi, ri = holes[i]
        for j in range(i + 1, len(holes)):
            kj, nj, Aj, Bj, rj = holes[j]
            if abs(Ai[0] - Aj[0]) > 6 or abs(Ai[1] - Aj[1]) > 6:
                continue
            d = segseg(Ai, Bi, Aj, Bj) - ri - rj
            key, lim = ('via hole to via hole', J['via_h2h']) if ki == kj == 'via' else ('pad hole to any hole', J['pad_h2h'])
            found.note(key, d, '%s / %s' % (ni, nj))
            if d < lim - 1e-6:
                found.under.append((key, d, lim, '%s / %s' % (ni, nj)))


def check_mask_dams(b, J, found):
    """solder mask dams: openings of pads of different nets on the same side, nearer than JLCPCB keeps a dam;
    returns those, (side, pad, pad, gap)"""
    mask_pairs = []
    for side, cu, mask in (('top', pcbnew.F_Cu, pcbnew.F_Mask), ('bottom', pcbnew.B_Cu, pcbnew.B_Mask)):
        ops = []
        for fp in b.GetFootprints():
            for p in fp.Pads():
                if not p.IsOnLayer(mask):
                    continue
                ps = p.GetEffectivePolygon(cu, pcbnew.ERROR_INSIDE)
                ex = p.GetSolderMaskExpansion(mask)
                if ex:
                    ps = ps.CloneDropTriangulation() if hasattr(ps, 'CloneDropTriangulation') else ps
                    ps.Inflate(ex, pcbnew.CORNER_STRATEGY_ROUND_ALL_CORNERS, pcbnew.FromMM(0.002))
                bb = ps.BBox()
                ops.append(('%s.%s' % (fp.GetReference(), p.GetNumber()), p.GetNetname(), ps,
                            (mm(bb.GetLeft()), mm(bb.GetTop()), mm(bb.GetRight()), mm(bb.GetBottom()))))
        for i in range(len(ops)):
            for j in range(i + 1, len(ops)):
                a1, a2 = ops[i][3], ops[j][3]
                if a1[0] - a2[2] > 0.3 or a2[0] - a1[2] > 0.3 or a1[1] - a2[3] > 0.3 or a2[1] - a1[3] > 0.3:
                    continue
                if ops[i][1] == ops[j][1] and ops[i][1]:
                    continue  # the same net: no dam needed
                d = polydist(ops[i][2], ops[j][2])
                found.note('mask dam between pads of different nets, ' + side, d, '%s / %s' % (ops[i][0], ops[j][0]))
                if d < J['mask_bridge'] - 1e-6:
                    mask_pairs.append((side, ops[i][0], ops[j][0], round(d, 4)))
    return mask_pairs


def check_silk(b, J, found):
    """silkscreen: line widths, text heights and strokes, and the gap to the pads' mask openings"""
    opens = openings(b)
    for owner, it in silk_items(b):
        L = it.GetLayer()
        if L not in SILK:
            continue
        Ln = b.GetLayerName(L)
        if it.Type() in (pcbnew.PCB_TEXT_T, pcbnew.PCB_FIELD_T):
            if not it.IsVisible() or not it.GetText():
                continue
            what = '%s "%s" %s' % (owner, it.GetText()[:16], Ln)
            for key, v, lim in (('silk text height', mm(it.GetTextHeight()), J['silk_text']),
                                ('silk text stroke', mm(it.GetTextThickness()), J['silk_stroke'])):
                found.note(key, v, what)
                if v < lim - 1e-6:
                    found.under.append((key, v, lim, what))
            h_, t_ = mm(it.GetTextHeight()), mm(it.GetTextThickness())
            if J['silk_stroke'] - 1e-6 <= t_ < h_ / J['silk_ratio'] - 1e-6:
                found.below_rec.append(('silk text stroke, 1:%d of its height' % J['silk_ratio'], t_,
                                        round(h_ / J['silk_ratio'], 4), what))
        elif it.Type() == pcbnew.PCB_SHAPE_T:
            if it.GetWidth() == 0 and it.IsSolidFill():
                continue
            what = '%s %s %s' % (owner, it.SHAPE_T_asString().replace('S_', '').lower(), Ln)
            found.note('silk line width', mm(it.GetWidth()), what)
            if mm(it.GetWidth()) < J['silk_line'] - 1e-6:
                found.under.append(('silk line width', mm(it.GetWidth()), J['silk_line'], what))
        else:
            continue
        g, name = gap(it.GetEffectiveShape(), near(it, opens[SILK[L]], pcbnew.FromMM(1.0)))
        if g is not None:
            found.note('silk to a pad', g, '%s / %s' % (what, name))
            if g < J['silk_pad'] - 0.0005:
                found.under.append(('silk to a pad', g, J['silk_pad'], '%s / %s' % (what, name)))


# copper spacing, hole to copper, copper to the edge: KiCad's DRC, which names one neighbour per track and layer,
# whichever its threads meet first. Three sets of rules:
# - probes wider than JLCPCB's numbers, for the smallest of each kind it met: a run can name a larger one than the
#   true smallest, and two runs can differ;
# - JLCPCB's minimums: whatever breaks one is reported, at least once per track;
# - what JLCPCB recommends for a plated hole to a track, the same way.
# Returns the rules of the last two.
def check_drc(b, board_path, J, found):
    tmp = tempfile.mkdtemp(prefix='jlc_geo_')
    name = os.path.splitext(os.path.basename(board_path))[0]

    def drc(rules):
        open(os.path.join(tmp, name + '.kicad_dru'), 'w').write('(version 1)\n' + rules + '\n')
        rep = os.path.join(tmp, 'drc.json')
        subprocess.run(['kicad-cli', 'pcb', 'drc', '--severity-all', '--units', 'mm', '--format', 'json', '-o', rep,
                        os.path.join(tmp, name + '.kicad_pcb')], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        v = json.load(open(rep)).get('violations', [])
        for x in v:
            x['items'] = sorted(i['description'] for i in x['items'])
        # in a set order: KiCad's threads list them in none
        return sorted(v, key=lambda x: (x['type'], x['description'], x['items']))

    pth = "A.Type == 'Pad' && A.Pad_Type == 'Through-hole' && B.Type != 'Via'"
    rule = '(rule "%s" %s(condition "%s") (constraint %s (min %.3fmm)))'
    jmin_rules = '\n'.join([
        '(rule "JLCPCB minimum: copper spacing" (constraint clearance (min %.3fmm)))' % J['space'],
        rule % ('JLCPCB minimum: pad to track', '', "A.Type == 'Pad' && (B.Type == 'Track' || B.Type == 'Via')",
                'clearance', J['pad_track']),
        rule % ('JLCPCB minimum: SMD pad to SMD pad', '',
                "A.Type == 'Pad' && B.Type == 'Pad' && A.Pad_Type == 'SMD' && B.Pad_Type == 'SMD'", 'clearance',
                J['smd_pad_pad']),
        rule % ('JLCPCB minimum: PTH to track, outer layers', '(layer outer) ', pth, 'hole_clearance', J['pth_track']),
        rule % ('JLCPCB minimum: PTH hole to copper, inner layers', '(layer inner) ', pth, 'hole_clearance',
                J['inner_pth_cu']),
        rule % ('JLCPCB minimum: NPTH hole to copper', '', "A.Type == 'Pad' && A.Pad_Type == 'NPTH, mechanical'",
                'hole_clearance', J['npth_track']),
        rule % ('JLCPCB minimum: via hole to copper', '', "A.Type == 'Via'", 'hole_clearance', J['via_hole_track']),
        '(rule "JLCPCB minimum: copper to board edge" (constraint edge_clearance (min %.3fmm)))' % J['edge']])
    jrec_rules = rule % ('JLCPCB recommends: PTH to track, outer layers', '(layer outer) ', pth, 'hole_clearance',
                         J['pth_track_rec'])
    try:
        shutil.copy(board_path, os.path.join(tmp, name + '.kicad_pcb'))
        pro = os.path.splitext(board_path)[0] + '.kicad_pro'
        if os.path.exists(pro):
            shutil.copy(pro, os.path.join(tmp, name + '.kicad_pro'))
        # two probe runs: KiCad reports one violation per pair, so a pair under the copper probe would hide its hole
        # clearance
        probe = drc('(rule "probe clearance" (constraint clearance (min 0.3mm)))\n'
                    '(rule "probe edge" (constraint edge_clearance (min 0.5mm)))')
        probe += drc('(rule "probe hole" (constraint hole_clearance (min 0.5mm)))')
        jmin, jrec = drc(jmin_rules), drc(jrec_rules)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    ACT = re.compile(r'actual ([0-9.]+) mm')
    LIM = re.compile(r' ([0-9.]+) mm; actual ([0-9.]+) mm')
    LAY = re.compile(r' on ((?:F|B|In\d+)\.Cu)')
    PADNM = re.compile(r'Pad (\S+) .*? of (\S+)')

    def kind(desc):
        for k in ('Track', 'Arc', 'Via', 'Pad', 'Zone', 'PTH pad', 'NPTH pad', 'Hole'):
            if desc.startswith(k):
                return {'Arc': 'Track'}.get(k, k)
        return desc.split(' ')[0]

    smd = {'%s.%s' % (fp.GetReference(), p.GetNumber()): p.GetAttribute() == pcbnew.PAD_ATTRIB_SMD
           for fp in b.GetFootprints() for p in fp.Pads()}
    for v in probe:
        m = ACT.search(v['description'])
        if not m:
            continue
        val = float(m.group(1))
        its = v['items']
        lay = LAY.search(' '.join(its))
        cls = 'outer' if (lay.group(1) if lay else '?') in ('F.Cu', 'B.Cu') else 'inner'
        where_s = ' / '.join(its)
        if v['type'] == 'clearance':
            ks = sorted(kind(x) for x in its)
            pair = '-'.join(ks)
            if ks == ['Pad', 'Pad']:
                names = [PADNM.search(x) for x in its]
                if all(names) and all(smd.get('%s.%s' % (n.group(2), n.group(1))) for n in names):
                    pair = 'SMD pad-SMD pad'
            found.note('copper spacing %s %s' % (cls, pair), val, where_s)
        elif v['type'] == 'hole_clearance':
            # whose hole: a plated pad's if one is in the pair, else the via's
            what = ('NPTH hole to copper' if any(x.startswith('NPTH pad') for x in its) else
                    'PTH hole to copper' if any(x.startswith('PTH pad') for x in its) else 'via hole to copper')
            found.note('%s %s' % (what, cls), val, where_s)
        elif v['type'] in ('copper_edge_clearance', 'edge_clearance'):
            found.note('copper to board edge', val, where_s)
    # e.g. "Hole clearance violation (rule 'JLCPCB recommends: PTH to track, outer layers' clearance 0.3500 mm; actual
    # 0.3100 mm)"
    RULE = re.compile(r"rule 'JLCPCB (?:minimum|recommends): ([^']*)'")
    for runs, out in ((jmin, found.under), (jrec, found.below_rec)):
        for v in runs:
            r, m = RULE.search(v['description']), LIM.search(v['description'])
            if r and m:
                out.append((r.group(1), float(m.group(2)), float(m.group(1)), ' / '.join(v['items'])))
    return dict(minimum=jmin_rules, recommended=jrec_rules)


def measure(board_path):
    b = pcbnew.LoadBoard(board_path)
    n_cu = b.GetCopperLayerCount()
    J = jlc(n_cu > 2)
    found = Found()
    check_tracks(b, J, found)
    vias, holes = check_vias(b, J, found)
    bga, near_pads = check_pads(b, J, found, holes)
    check_pad_copper(b, J, found, near_pads)
    check_holes(J, found, holes)
    mask_pairs = check_mask_dams(b, J, found)
    check_silk(b, J, found)
    drc_rules = check_drc(b, board_path, J, found)

    eb = b.GetBoardEdgesBoundingBox()
    return dict(board=os.path.basename(board_path), copper_layers=n_cu,
                size_mm=(round(mm(eb.GetWidth()), 2), round(mm(eb.GetHeight()), 2)), jlc=J,
                vias={'%.3f/%.3f' % k: n for k, n in sorted(vias.items())}, measured=found.measured,
                under=[dict(item=i, value=round(v, 4), limit=l, where=w) for i, v, l, w in found.under],
                below_recommended=[dict(item=i, value=round(v, 4), recommended=l, where=w)
                                   for i, v, l, w in found.below_rec],
                mask_dams_missing=mask_pairs, drc_rules=drc_rules,
                needs=[dict(what='ENIG', why='%s: %d round SMD pads of %.3f mm' % (r, n, d), rule='JLCPCB: BGA pads of '
                            '%.2f-%.2f mm need ENIG' % J['bga_enig']) for (r, d), n in sorted(bga.items())])


def text(out):
    J = out['jlc']
    L = ['%s: %d copper layers, %.2f x %.2f mm, against JLCPCB\'s PCB capabilities (jlcpcb.com/capabilities/'
         'pcb-capabilities, read on 2026-12-23; 1 oz copper, green mask).' % (out['board'], out['copper_layers'],
                                                                                 out['size_mm'][0], out['size_mm'][1]), '']
    L.append('Vias (hole/diameter, mm x count): ' + (', '.join('%s x%d' % kv for kv in out['vias'].items()) or 'none'))
    for k in out['vias']:
        h, dd = (float(x) for x in k.split('/'))
        if h < J['via_hole_pref'] - 1e-6 or (h <= 0.25 + 1e-6 and dd < 0.45 - 1e-6):
            L.append('  %s: order with JLCPCB\'s via option for it, at extra cost (a 0.15 hole, or a 0.2/0.25 hole '
                     'with a diameter under 0.45).' % k)
    for n in out['needs']:
        L.append('Surface finish: %s, for %s (%s).' % (n['what'], n['why'], n['rule']))
    bga = out['measured'].get('BGA pad, smaller side')
    if bga and not out['needs']:
        L.append('Surface finish: no ENIG for the BGA pads: %d, the smallest %.3f mm (%s), where JLCPCB asks for ENIG '
                 'for BGA pads of %.2f-%.2f mm.' % ((bga['n'], bga['min'], bga['at']) + tuple(J['bga_enig'])))
    L += ['', 'Smallest measured (item: value | where | JLCPCB\'s minimum):']
    lim_of = {
        'track width': J['track'], 'via hole': J['via_hole'], 'via diameter': J['via_dia'], 'via ring': J['via_ring'],
        'PTH hole': J['drill_min'], 'plated slot width': J['plated_slot'], 'PTH ring': J['pth_ring'],
        'NPTH hole': J['npth_min'], 'SMD pad, smaller side': J['smd_pad'], 'via hole to via hole': J['via_h2h'],
        'pad hole to any hole': J['pad_h2h'], 'mask dam': J['mask_bridge'], 'silk line width': J['silk_line'],
        'silk text height': J['silk_text'], 'silk text stroke': J['silk_stroke'], 'silk to a pad': J['silk_pad'],
        'copper to board edge': J['edge'], 'PTH hole to copper outer': J['pth_track'],
        'PTH hole to copper inner': J['inner_pth_cu'], 'via hole to copper outer': J['via_hole_track'],
        'via hole to copper inner': J['inner_via_cu'], 'NPTH hole to copper': J['npth_track'], 'copper spacing': J['space'],
        'BGA pad, smaller side': J['bga_enig'][0], 'BGA pad to copper of another net': J['pad_track'],
        'mask opening to copper of another net': MASK_TO_COPPER,
    }
    res = out['measured']
    for k in sorted(res):
        lim = next((v for p, v in sorted(lim_of.items(), key=lambda kv: -len(kv[0])) if k.startswith(p)), None)
        if k.startswith('copper spacing') and 'SMD pad-SMD pad' in k:
            lim = J['smd_pad_pad']
        elif k.startswith('copper spacing') and 'Pad' in k and ('Track' in k or 'Via' in k):
            lim = J['pad_track']
        flag = '' if lim is None or res[k]['min'] >= lim - 1e-6 else '  <- under the minimum'
        L.append('  %s: %.3f | %s | %s%s' % (k, res[k]['min'], res[k]['at'][:110], '>= %.2f' % lim if lim is not None else '-', flag))
    L += ['', 'Copper spacing, hole to copper and copper to the board\'s edge above are the smallest that KiCad\'s DRC met '
              'with probe rules (under 0.3, 0.5 and 0.5 mm; what is not listed is wider). Its DRC names one neighbour per '
              'track, so the true smallest can be a little smaller and two runs can name different ones. Whether any is '
              'under JLCPCB\'s minimum is a second DRC, with those minimums as its rules (in the .json, drc_rules), '
              'which reports every track that breaks one; the plated holes against what JLCPCB recommends, a third.', '']
    if out['under']:
        L.append('Under JLCPCB\'s minimum (%d):' % len(out['under']))
        for u in out['under']:
            L.append('  %s: %.3f < %.2f | %s' % (u['item'], u['value'], u['limit'], u['where'][:140]))
    else:
        L.append('Under JLCPCB\'s minimum: none.')
    if out['below_recommended']:
        groups = {}
        for u in out['below_recommended']:
            groups.setdefault((u['item'], round(u['value'], 3), u['recommended']), []).append(u['where'])
        L += ['', 'At or over the minimum, under what JLCPCB recommends:']
        for (i, v, r), ws in sorted(groups.items()):
            L.append('  %s: %.3f (recommended >= %.3f) | %d: %s' % (i, v, r, len(ws), ', '.join(ws[:6]) + (' ...' if len(ws) > 6 else '')))
    if out['mask_dams_missing']:
        L += ['', 'Pads of different nets whose mask openings are nearer than %.2f (JLCPCB opens them as one): %d'
              % (J['mask_bridge'], len(out['mask_dams_missing']))]
        for s, a1, a2, dd in out['mask_dams_missing'][:40]:
            L.append('  %s %s / %s: %.3f' % (s, a1, a2, dd))
    return '\n'.join(L) + '\n'


def main():
    if len(sys.argv) != 3:
        sys.exit('usage: python3 tools/jlc_geo.py <board.kicad_pcb> <out prefix>')
    out = measure(sys.argv[1])
    json.dump(out, open(sys.argv[2] + '.json', 'w'), indent=1, ensure_ascii=False, sort_keys=True)
    t = text(out)
    open(sys.argv[2] + '.txt', 'w').write(t)
    sys.stdout.write(t)


if __name__ == '__main__':
    main()
