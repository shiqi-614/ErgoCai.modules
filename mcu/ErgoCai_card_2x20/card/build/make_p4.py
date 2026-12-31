# make_p4.py: make_card17.py, J3 the pin header when the spec has one (its plastic and pins as a VRML).
# round 17: the M.2 card's KiCad board from card17.json (spec17.py). As make_card16.py, plus texts on
# either silkscreen (B.SilkS mirrored) and a red LED colour; 2 or 4 copper layers.
# Run in kicad/kicad:9.0.2: python3 make_card17.py <card17.json> <footprint dir> <out.kicad_pcb> <models dir>
import json, math, os, sys
import pcbnew
import kseed  # noqa: F401  (deterministic UUIDs)

d = json.load(open(sys.argv[1]))
spec = d['spec']
lib, out, models = sys.argv[2:5]
O = (100.0, 100.0)  # where the card's frame is on the sheet
mm = pcbnew.FromMM
P = lambda x, y: pcbnew.VECTOR2I(mm(O[0] + x), mm(O[1] + y))

board = pcbnew.BOARD()
board.SetCopperLayerCount(d.get('layers', 2))
if d.get('layers', 2) == 4:
    board.SetLayerType(pcbnew.In1_Cu, pcbnew.LT_POWER)  # the GND plane; Freerouting routes In2 and the outer layers
ds = board.GetDesignSettings()
ds.SetBoardThickness(mm(spec['thickness']))

for e in spec['edges']:
    s = pcbnew.PCB_SHAPE(board)
    if 'line' in e:
        s.SetShape(pcbnew.SHAPE_T_SEGMENT)
        s.SetStart(P(*e['line'][0]))
        s.SetEnd(P(*e['line'][1]))
    else:
        s.SetShape(pcbnew.SHAPE_T_ARC)
        s.SetArcGeometry(P(*e['arc'][0]), P(*e['arc'][1]), P(*e['arc'][2]))
    s.SetLayer(pcbnew.Edge_Cuts)
    s.SetWidth(mm(0.05))
    board.Add(s)

nets = {}
def net(name):
    if name not in nets:
        n = pcbnew.NETINFO_ITEM(board, name)
        board.Add(n)
        nets[name] = n
    return nets[name]

COLOURS = {'BLACK': (0.1, 0.1, 0.1), 'GOLD': (0.86, 0.69, 0.27), 'TIN': (0.78, 0.78, 0.8), 'SHIELD': (0.72, 0.73, 0.76),
           'WHITE': (0.92, 0.92, 0.9), 'TAN': (0.66, 0.55, 0.38),
           'RED': (0.85, 0.12, 0.1)}
def box_wrl(path, body, h, colour, z0=0.0):
    # VRML in 0.1 inch, y up (the footprint's y negated); the box from z0 (below the board's top if negative: a part
    # sunk through a slot) to z0 + h
    x0, x1, y0, y1 = [v / 2.54 for v in body]
    za, z = z0 / 2.54, (z0 + h) / 2.54
    p = [(x0, -y1, za), (x1, -y1, za), (x1, -y0, za), (x0, -y0, za), (x0, -y1, z), (x1, -y1, z), (x1, -y0, z), (x0, -y0, z)]
    q = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    tris = [t for a, b, c, e in q for t in ((a, b, c), (a, c, e))]
    c = ' '.join(str(v) for v in COLOURS[colour])
    with open(path, 'w') as f:
        f.write('#VRML V2.0 utf8\nShape {\n  appearance Appearance { material Material { diffuseColor %s } }\n'
                '  geometry IndexedFaceSet {\n    solid FALSE\n    coord Coordinate { point [ %s ] }\n    coordIndex [ %s ]\n  }\n}\n'
                % (c, ', '.join('%.4f %.4f %.4f' % v for v in p), ','.join('%d,%d,%d,-1' % t for t in tris)))

def place(name, ref, value, at, rot, lib=lib):
    fp = pcbnew.FootprintLoad(lib, name)
    assert fp, name
    fp.SetReference(ref)
    fp.SetValue(value)
    board.Add(fp)
    fp.SetPosition(P(*at))
    fp.SetOrientationDegrees(rot)
    fp.Reference().SetLayer(pcbnew.F_Fab)  # the silkscreen keeps only the card's name and pin 1 marks
    return fp

os.makedirs(models, exist_ok=True)
H = spec.get('header')
if H:   # the header through the card: its plastic under the card (z -t - plastic_h .. -t), the pins pin_mate below
        # the plastic and pin_tail above it, through the card (the 2x20: plastic -3.0..-1.0, the pins -6.9..+1.8)
    edge = place(H['fp'], 'J3', H['part'], (0, 0), 0)
    edge.SetDNP(False)
    x0, x1, y0, y1 = H['plastic']
    t, hp = spec['thickness'], H['plastic_h']
    boxes = [((x0, x1, -y1, -y0), -t - hp, -t, 'BLACK')]
    for pad in edge.Pads():
        c = pad.GetPosition()
        px, py = pcbnew.ToMM(c.x) - O[0], pcbnew.ToMM(c.y) - O[1]
        s = H['pin_sq'] / 2
        boxes.append(((px - s, px + s, -py - s, -py + s), -t - hp - H['pin_mate'], -t + H['pin_tail'], 'GOLD'))
    wrl = os.path.join(models, 'J3.wrl')
    with open(wrl, 'w') as f:
        f.write('#VRML V2.0 utf8\n')
        for (bx0, bx1, by0, by1), za, zb, col in boxes:
            p = [(bx0, by0, za), (bx1, by0, za), (bx1, by1, za), (bx0, by1, za), (bx0, by0, zb), (bx1, by0, zb), (bx1, by1, zb), (bx0, by1, zb)]
            q = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
            tris = [tt for a_, b_, c_, e_ in q for tt in ((a_, b_, c_), (a_, c_, e_))]
            f.write('Shape {\n  appearance Appearance { material Material { diffuseColor %s } }\n'
                    '  geometry IndexedFaceSet {\n    solid FALSE\n    coord Coordinate { point [ %s ] }\n    coordIndex [ %s ]\n  }\n}\n'
                    % (' '.join(str(v) for v in COLOURS[col]), ', '.join('%.4f %.4f %.4f' % tuple(v / 2.54 for v in pt) for pt in p),
                       ','.join('%d,%d,%d,-1' % tt for tt in tris)))
    m3 = pcbnew.FP_3DMODEL()
    m3.m_Filename = wrl
    edge.Models().append(m3)
else:
    edge = place('M.2_E_CardEdge_2242', 'J3', 'M.2 key E edge', (0, 0), 0)
for pad in edge.Pads():
    name = spec['pins'].get(pad.GetNumber(), '')
    if name:
        pad.SetNet(net(name))
fps = {}
for p in d['parts']:
    # a part may name its own footprint folder ('lib'): loading a footprint parses its whole folder, and each parsed
    # footprint takes UUIDs from the seeded generator, so a new footprint in the shared folder would renumber the rest
    fp = place(p['fp'], p['ref'], p['value'], p['at'], p['rot'], p.get('lib', lib))
    fps[p['ref']] = fp
    pn = d['chip']['nets'] if p['ref'] == 'U1' else p.get('nets', {})
    for pad in fp.Pads():
        name = 'GND' if (p['ref'] == 'U1' and pad.GetNumber() == 'EP') else pn.get(pad.GetNumber(), '')
        if name:
            pad.SetNet(net(name))
    if p.get('dnp'):
        fp.SetDNP(True)
    m = fp.Models()
    while len(m):
        m.pop()
    wrl = os.path.join(models, p['ref'] + '.wrl')
    box_wrl(wrl, p['body'], p['h'], p['colour'], p.get('z0', 0.0))
    m3 = pcbnew.FP_3DMODEL()
    m3.m_Filename = wrl
    m.append(m3)

# a part may name nets to set on its pads once every part is placed ('nets_after'): each new net takes a UUID from the
# seeded generator, so a net first named there is made after the last part and every part keeps its UUID
for p in d['parts']:
    for num, name in p.get('nets_after', {}).items():
        hit = [pad for pad in fps[p['ref']].Pads() if pad.GetNumber() == num]
        assert hit, (p['ref'], num)
        for pad in hit:
            pad.SetNet(net(name))

LAYER = {'F': pcbnew.F_Cu, 'B': pcbnew.B_Cu, 'In1': pcbnew.In1_Cu, 'In2': pcbnew.In2_Cu}
LAYERS_ALL = [pcbnew.F_Cu, pcbnew.In1_Cu, pcbnew.In2_Cu, pcbnew.B_Cu] if d.get('layers', 2) == 4 else [pcbnew.F_Cu, pcbnew.B_Cu]
for t in d.get('tracks', []):
    pts = t['pts']
    for a, b in zip(pts, pts[1:]):
        s = pcbnew.PCB_TRACK(board)
        s.SetStart(P(*a))
        s.SetEnd(P(*b))
        s.SetWidth(mm(t['w']))
        s.SetLayer(LAYER[t['layer']])
        s.SetNet(net(t['net']))
        s.SetLocked(True)
        board.Add(s)
for v in d.get('vias', []):
    s = pcbnew.PCB_VIA(board)
    s.SetPosition(P(*v['at']))
    s.SetDrill(mm(v['drill']))
    for L in LAYERS_ALL:
        s.SetWidth(L, mm(v['d']))
    s.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
    s.SetNet(net(v['net']))
    s.SetLocked(True)
    board.Add(s)

def area(name, pts, layers, rule=None, netname=None, prio=0, clearance=None, minw=None):
    z = pcbnew.ZONE(board)
    ls = pcbnew.LSET()
    for L in layers:
        ls.AddLayer(LAYER[L])
    z.SetLayerSet(ls)
    if rule:
        z.SetIsRuleArea(True)
        z.SetZoneName(name)
        z.SetDoNotAllowTracks(not rule['tracks'])
        z.SetDoNotAllowVias(not rule['vias'])
        z.SetDoNotAllowPads(not rule['pads'])
        (z.SetDoNotAllowZoneFills if hasattr(z, 'SetDoNotAllowZoneFills') else z.SetDoNotAllowCopperPour)(not rule['pour'])
        z.SetDoNotAllowFootprints(not rule['footprints'])
    else:
        z.SetNet(net(netname))
        z.SetAssignedPriority(prio)
        z.SetLocalClearance(mm(clearance))
        z.SetMinThickness(mm(minw))
        z.SetPadConnection(pcbnew.ZONE_CONNECTION_FULL)
        z.SetIslandRemovalMode(pcbnew.ISLAND_REMOVAL_MODE_ALWAYS)
    o = z.Outline()
    o.NewOutline()
    for x, y in pts:
        o.Append(mm(O[0] + x), mm(O[1] + y))
    board.Add(z)
    return z

for a in d.get('rule_areas', []):
    area(a['name'], a['pts'], a['layers'], rule=a['rule'])
for z in d.get('zones', []):
    area(z['name'], z['pts'], z['layers'], netname=z['net'], prio=z.get('prio', 0), clearance=z['clearance'],
         minw=z['minw'])

for t in d.get('texts', []):
    s = pcbnew.PCB_TEXT(board)
    s.SetText(t['text'])
    s.SetPosition(P(*t['at']))
    s.SetTextAngleDegrees(t.get('rot', 0))
    if t.get('layer') == 'B.SilkS':
        s.SetLayer(pcbnew.B_SilkS)
        s.SetMirrored(True)
    else:
        s.SetLayer(pcbnew.F_SilkS)
    s.SetTextSize(pcbnew.VECTOR2I(mm(t['size']), mm(t['size'])))
    s.SetTextThickness(mm(t['thick']))
    board.Add(s)

pcbnew.SaveBoard(out, board)
print('saved', out, len(board.GetFootprints()), 'footprints', len(nets), 'nets', len(board.GetTracks()), 'tracks+vias')
