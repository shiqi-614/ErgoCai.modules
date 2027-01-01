#!/usr/bin/env python3
# Writes the files JLCPCB makes and assembles a board from, as its KiCad 9 guides ask (jlcpcb.com/help, "How to
# generate Gerber and drill files in KiCad 9" and "How to generate the BOM and Centroid file from KiCad"):
# - <name>-gerbers.zip: RS-274X Gerbers with Protel file extensions, X2 and netlist attributes, 4.6 mm, of every
#   copper layer in stackup order, both masks, silkscreens and pastes, and Edge.Cuts; and the Excellon drill files:
#   mm, absolute origin, decimal, alternate oval holes, plated and non-plated holes in separate files. The zones are
#   refilled first, as the Plot dialog's "Check zone fills before plotting"; the report gives each zone's area as
#   saved and as refilled.
# - <name>-bom.csv: Comment, Designator, Footprint, JLCPCB Part #; a row per value, footprint and LCSC number.
# - <name>-cpl.csv: Designator, Mid X, Mid Y, Layer, Rotation, for the same parts as the BOM. A board with no part
#   for JLCPCB to assemble gets neither.
# - <name>-fab.json: the report: layers, files, BOM and CPL rows, the parts left out and why, the corrections used,
#   the zones' areas.
# - with --drc: <name>-drc.json and <name>-drc.rpt, KiCad's DRC of the refilled board, all severities, with the
#   board's own rules (the .kicad_dru beside its .kicad_pro) or those of --rules; with the schematic beside the
#   board, its parity too.
# - with --geo: <name>-jlc-geo.txt and .json, tools/jlc_geo.py's report of the refilled board: its smallest features
#   against JLCPCB's capabilities.
# The parts: those not DNP, not excluded from the BOM or the position files, that are SMD (their footprint's
# attribute), and with --tht the through-hole ones too; each needs its LCSC number in the field "LCSC Part" (or
# "LCSC Part #", "LCSC", "JLCPCB Part #", "LCSC Part Number", "JLC Part"), or the run stops (--allow-missing: such a
# part is left out instead).
# The CPL places each part as JLCPCB's own footprint for it (the JLCEDA/EasyEDA library's) wants: its origin and
# rotation, which can differ from the KiCad footprint's. A footprint's fields say by how much, as JLCPCB's
# Fabrication Toolkit (github.com/bennymeg/Fabrication-Toolkit) reads them: "FT Rotation Offset" (degrees, CCW)
# and "FT Position Offset" ("x,y", mm, in the footprint's own frame, y up), such that the KiCad footprint's pads =
# the JLCPCB footprint's turned by the rotation offset, then moved by the position offset. Mid X/Y are the anchor
# plus that offset, in the Gerbers' coordinates (x, -y, absolute); Rotation is the orientation plus the offset on
# the top, and 180 - orientation plus the offset on the bottom (JLCPCB reads a bottom part's rotation as seen from
# below), as the toolkit with its own rotation table off (that table guesses by footprint name, and turns a QFN
# whose footprint already matches JLCPCB's by 90 degrees).
# Run it where KiCad 9's Python and kicad-cli are, e.g. the kicad/kicad:9.0.2 image.
# usage: python3 tools/jlc_fab.py <board.kicad_pcb> <out dir> [--tht] [--allow-missing] [--drc] [--rules <.kicad_dru>]
#                                 [--geo]
import argparse
import csv
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile

import pcbnew

LCSC_FIELDS = ('LCSC Part', 'LCSC Part #', 'LCSC', 'JLCPCB Part #', 'LCSC Part Number', 'JLC Part')
ROT_FIELD, POS_FIELD = 'FT Rotation Offset', 'FT Position Offset'


def natural(s):
    return [int(x) if x.isdigit() else x for x in re.split(r'(\d+)', s)]


def fields(fp):
    return {f.GetName(): f.GetText() for f in fp.GetFields()}


def number(x):
    """'270', '12.5'"""
    x = round(x, 4) % 360.0
    return ('%.4f' % x).rstrip('0').rstrip('.') if x else '0'


def zone_areas(board):
    out = []
    for z in board.Zones():
        if z.GetIsRuleArea():
            continue
        for layer in z.GetLayerSet().Seq():
            out.append(dict(uuid=z.m_Uuid.AsString(), name=z.GetZoneName(), net=z.GetNetname(),
                            layer=board.GetLayerName(layer),
                            area=z.GetFilledPolysList(layer).Area() / 1e12 if z.HasFilledPolysForLayer(layer) else 0.0))
    return out


def parts(board, tht, allow_missing):
    """the parts for the BOM and CPL, and those left out with the reason"""
    use, out, missing = [], [], []
    refs = {}
    for fp in board.GetFootprints():
        ref = fp.GetReference()
        refs[ref] = refs.get(ref, 0) + 1
        f = fields(fp)
        attrs = fp.GetAttributes()
        kind = 'SMD' if attrs & pcbnew.FP_SMD else 'THT' if attrs & pcbnew.FP_THROUGH_HOLE else 'other'
        why = ('DNP' if fp.IsDNP() else 'excluded from the BOM' if fp.IsExcludedFromBOM()
               else 'excluded from the position files' if fp.IsExcludedFromPosFiles()
               else None if kind == 'SMD' or (kind == 'THT' and tht)
               else 'through-hole (hand soldered; --tht adds it)' if kind == 'THT'
               else 'neither SMD nor through-hole')
        lcsc = next((f[k].strip() for k in LCSC_FIELDS if f.get(k, '').strip()), '')
        if why is None and not lcsc:
            if not allow_missing:
                missing.append(ref)
                continue
            why = 'no LCSC number'
        if why:
            out.append(dict(ref=ref, value=fp.GetValue(), footprint=str(fp.GetFPID().GetLibItemName()), why=why))
            continue
        use.append((fp, f, lcsc, kind))
    dup = sorted(r for r, n in refs.items() if n > 1)
    if dup or missing:
        sys.exit('%s%s' % ('the same reference on more than one footprint: %s; ' % ', '.join(dup) if dup else '',
                           'no LCSC number: %s' % ', '.join(sorted(missing, key=natural)) if missing else ''))
    return use, sorted(out, key=lambda p: natural(p['ref']))


def placement(fp, f):
    """(Mid X, Mid Y, layer, rotation) as JLCPCB places its footprint, and the corrections used"""
    x, y = pcbnew.ToMM(fp.GetPosition().x), -pcbnew.ToMM(fp.GetPosition().y)
    th = fp.GetOrientation().AsDegrees()
    bottom = fp.IsFlipped()
    try:
        rot_off = float(f.get(ROT_FIELD, '').strip() or 0)
        dx, dy = (float(v) for v in f[POS_FIELD].split(',')) if f.get(POS_FIELD, '').strip() else (0.0, 0.0)
    except ValueError:
        sys.exit('%s: "%s" or "%s" is not a number ("x,y" for the position)' % (fp.GetReference(), ROT_FIELD, POS_FIELD))
    c, s = math.cos(math.radians(th)), math.sin(math.radians(th))
    if bottom:
        # the footprint is mirrored left-right on the bottom: (x, y) -> R(180 - th) then mirror x
        x, y = x + dx * c + dy * s, y + dx * s - dy * c
        rot = 180.0 - th + rot_off
    else:
        x, y = x + dx * c - dy * s, y + dx * s + dy * c
        rot = th + rot_off
    used = {k: f[k] for k in (ROT_FIELD, POS_FIELD) if f.get(k, '').strip()}
    return x, y, 'Bottom' if bottom else 'Top', rot, used


def run(cmd):
    r = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, universal_newlines=True)
    if r.returncode:
        sys.exit('%s failed (%d):\n%s' % (' '.join(cmd[:4]), r.returncode, r.stdout))
    return r.stdout


def refill(a, src, name, tmp):
    """the board with its project, rules and schematic, refilled, in tmp: the board, its file there, and its zones'
    areas as saved and as refilled"""
    for ext in ('.kicad_pro', '.kicad_dru', '.kicad_sch'):
        p = os.path.splitext(src)[0] + ext
        if os.path.exists(p):
            shutil.copy(p, os.path.join(tmp, name + ext))
    if a.rules:
        shutil.copy(a.rules, os.path.join(tmp, name + '.kicad_dru'))
    board = pcbnew.LoadBoard(src)
    saved = zone_areas(board)
    pcbnew.ZONE_FILLER(board).Fill(board.Zones())
    refilled = zone_areas(board)
    filled = os.path.join(tmp, name + '.kicad_pcb')
    pcbnew.SaveBoard(filled, board)
    zones = [dict(z, saved_mm2=round(z.pop('area'), 4), refilled_mm2=round(r['area'], 4)) for z, r in zip(saved, refilled)]
    for z in zones:
        del z['uuid']
    return board, filled, zones


def plot(a, board, filled, tmp, name):
    """the Gerbers and the drill files, zipped: the copper layers, the layers plotted, the files and the zip"""
    n = board.GetCopperLayerCount()
    copper = ['F.Cu'] + ['In%d.Cu' % i for i in range(1, n - 1)] + ['B.Cu']
    layers = copper + ['F.Paste', 'B.Paste', 'F.Silkscreen', 'B.Silkscreen', 'F.Mask', 'B.Mask', 'Edge.Cuts']
    g = os.path.join(tmp, 'gerbers')
    os.makedirs(g)
    run(['kicad-cli', 'pcb', 'export', 'gerbers', '-o', g + '/', '-l', ','.join(layers), '--precision', '6', filled])
    run(['kicad-cli', 'pcb', 'export', 'drill', '-o', g + '/', '--format', 'excellon', '--drill-origin', 'absolute',
         '--excellon-units', 'mm', '--excellon-zeros-format', 'decimal', '--excellon-oval-format', 'alternate',
         '--excellon-separate-th', filled])
    files = sorted(os.listdir(g))
    zpath = os.path.join(a.out, name + '-gerbers.zip')
    with zipfile.ZipFile(zpath, 'w', zipfile.ZIP_DEFLATED) as z:
        for fn in files:
            info = zipfile.ZipInfo(fn, (1980, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(info, open(os.path.join(g, fn), 'rb').read())
    return copper, layers, files, zpath


def bom_cpl(a, board, name):
    """the BOM and the CPL, written: their rows, the corrections used and the parts left out"""
    use, left_out = parts(board, a.tht, a.allow_missing)
    groups = {}
    cpl, corrections = [], []
    for fp, f, lcsc, kind in use:
        ref = fp.GetReference()
        fpname = str(fp.GetFPID().GetLibItemName())
        groups.setdefault((fp.GetValue(), fpname, lcsc), []).append(ref)
        x, y, layer, rot, used = placement(fp, f)
        cpl.append(dict(Designator=ref, **{'Mid X': '%.4fmm' % (round(x, 4) + 0.0), 'Mid Y': '%.4fmm' % (round(y, 4) + 0.0)},
                        Layer=layer, Rotation=number(rot)))
        if used:
            corrections.append(dict(ref=ref, footprint=fpname, lcsc=lcsc, **used))
    bom = [dict(Comment=v, Designator=','.join(sorted(r, key=natural)), Footprint=fpn, **{'JLCPCB Part #': l})
           for (v, fpn, l), r in groups.items()]
    bom.sort(key=lambda row: natural(row['Designator'].split(',')[0]))
    cpl.sort(key=lambda row: natural(row['Designator']))
    for fn, rows, cols in ((name + '-bom.csv', bom, ['Comment', 'Designator', 'Footprint', 'JLCPCB Part #']),
                           (name + '-cpl.csv', cpl, ['Designator', 'Mid X', 'Mid Y', 'Layer', 'Rotation'])):
        if not rows:
            continue
        with open(os.path.join(a.out, fn), 'w', newline='', encoding='utf-8') as fh:
            w = csv.DictWriter(fh, cols)
            w.writeheader()
            w.writerows(rows)
    bom_refs = sorted((r for row in bom for r in row['Designator'].split(',')), key=natural)
    assert bom_refs == [row['Designator'] for row in cpl]
    return bom, cpl, corrections, left_out


def run_drc(a, src, filled, tmp, name):
    """KiCad's DRC of the refilled board, written: its rules and counts for the report"""
    out = os.path.join(a.out, name + '-drc')
    cmd = ['kicad-cli', 'pcb', 'drc', '--severity-all', '--units', 'mm']
    if os.path.exists(os.path.join(tmp, name + '.kicad_sch')):
        cmd.append('--schematic-parity')
    run(cmd + ['--format', 'json', '-o', out + '.json', filled])
    run(cmd + ['-o', out + '.rpt', filled])
    d = json.load(open(out + '.json'))
    count = {}
    for v in d.get('violations', []):
        count[(v['type'], v['severity'])] = count.get((v['type'], v['severity']), 0) + 1
    return dict(rules=os.path.basename(a.rules) if a.rules else (name + '.kicad_dru' if os.path.exists(
                    os.path.splitext(src)[0] + '.kicad_dru') else "the board's own settings"),
                violations={'%s (%s)' % k: n for k, n in sorted(count.items())},
                unconnected=len(d.get('unconnected_items', [])),
                parity=len(d.get('schematic_parity', [])) if '--schematic-parity' in cmd else None)


def run_geo(a, filled, name):
    """tools/jlc_geo.py's report of the refilled board, written, and read back"""
    run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'jlc_geo.py'), filled,
         os.path.join(a.out, name + '-jlc-geo')])
    return json.load(open(os.path.join(a.out, name + '-jlc-geo.json')))


def summary(name, n, zpath, report, geo):
    """what was written, printed"""
    files, bom, cpl, sides = report['files'], report['bom'], report['cpl'], report['sides']
    corrections, left_out, zones, drc = report['corrections'], report['left_out'], report['zones'], report['drc']
    print('%s: %d copper layers, %d files in %s' % (name, n, len(files), os.path.basename(zpath)))
    print('BOM %d rows, CPL %d parts (%s)%s' % (len(bom), len(cpl), ', '.join(sides) or 'none',
                                              ', two-sided assembly' if len(sides) == 2 else
                                              ': nothing to assemble, no BOM or CPL written' if not cpl else ''))
    for c in corrections:
        print('  %s %s %s: %s' % (c['ref'], c['footprint'], c['lcsc'],
                                 ', '.join('%s %s' % (k, c[k]) for k in (ROT_FIELD, POS_FIELD) if k in c)))
    for p in left_out:
        print('  left out %s %s (%s): %s' % (p['ref'], p['value'], p['footprint'], p['why']))
    moved = [z for z in zones if abs(z['refilled_mm2'] - z['saved_mm2']) > 0.001]
    print('zones: %d, %d changed by the refill%s' % (len(zones), len(moved), ''.join(
        '\n  %s %s %s: %.3f -> %.3f mm2' % (z['name'] or '(no name)', z['net'], z['layer'], z['saved_mm2'], z['refilled_mm2'])
        for z in moved)))
    if drc:
        print('DRC (%s): %s; unconnected %d%s' % (drc['rules'], ', '.join('%s %d' % kv for kv in drc['violations'].items()) or
                                                 'no violations', drc['unconnected'],
                                                 '' if drc['parity'] is None else '; parity %d' % drc['parity']))
    if geo:
        print('JLCPCB geometry: %d under the minimum, %d under the recommended value' % (len(geo['under']),
                                                                                    len(geo['below_recommended'])))


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('board')
    ap.add_argument('out')
    ap.add_argument('--tht', action='store_true', help='through-hole parts into the BOM and CPL too')
    ap.add_argument('--allow-missing', action='store_true', help='leave out a part without an LCSC number')
    ap.add_argument('--drc', action='store_true', help="KiCad's DRC of the refilled board")
    ap.add_argument('--rules', help='a .kicad_dru to run the DRC with instead of the board\'s own')
    ap.add_argument('--geo', action='store_true', help="tools/jlc_geo.py's report of the refilled board")
    a = ap.parse_args()
    src = os.path.abspath(a.board)
    name = os.path.splitext(os.path.basename(src))[0]
    os.makedirs(a.out, exist_ok=True)
    tmp = tempfile.mkdtemp(prefix='jlc_fab_')
    try:
        board, filled, zones = refill(a, src, name, tmp)
        copper, layers, files, zpath = plot(a, board, filled, tmp, name)
        bom, cpl, corrections, left_out = bom_cpl(a, board, name)
        drc = run_drc(a, src, filled, tmp, name) if a.drc else None
        geo = run_geo(a, filled, name) if a.geo else None

        sides = sorted({row['Layer'] for row in cpl})
        report = dict(board=os.path.basename(src), copper_layers=copper, layers=layers, files=files,
                      parts=len(cpl), sides=sides, bom=bom, cpl=cpl, left_out=left_out, corrections=corrections,
                      zones=zones, drc=drc)
        json.dump(report, open(os.path.join(a.out, name + '-fab.json'), 'w'), indent=1, ensure_ascii=False)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    summary(name, board.GetCopperLayerCount(), zpath, report, geo)


if __name__ == '__main__':
    main()
