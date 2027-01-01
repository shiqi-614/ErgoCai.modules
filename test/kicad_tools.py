#!/usr/bin/env python3
# tools/jlc_fab.py (with --geo, tools/jlc_geo.py too) and tools/silk_min.py run again on the repository's boards and
# checked against what they gave before (test/kicad_tools.json: the sha256 of each file a run writes and of what it
# prints). What changes from one run to the next is taken out first: the dates in the Gerbers, the drill and job files
# and the DRC's reports, the temporary folder's name, and in -jlc-geo what the DRC measured with the probe rules (KiCad's
# DRC names one neighbour per track, whichever its threads meet first, so the counts, and per the card's jlc/README.md
# the smallest values and where, can change). Each run writes into a temporary folder of its own, so nothing in the
# repository changes.
# Run it from the repository's root in the image the tools run in:
#   docker run --rm --platform linux/amd64 --user "$(id -u):$(id -g)" -e HOME=/tmp -v "$PWD":/w -w /w kicad/kicad:9.0.2 \
#     python3 test/kicad_tools.py [--save] [--keep <folder>]
# --save: write test/kicad_tools.json from this run, after a change that is meant to change what they give
# --keep: leave each run's files in <folder>/<run>, to see what differs
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RECORD = os.path.join(ROOT, 'test', 'kicad_tools.json')
EPAPER = 'e-paper/2.13inch/2.13inch.kicad_pcb'
JOYSTICK = 'joystick/Alpsalpine-pogo/Alpsalpine-pogo.kicad_pcb'
CARD = 'mcu/ErgoCai_card_2x20/card/ErgoCai_nRF52840_Card_2x20.kicad_pcb'
RUNS = {
    'jlc_fab e-paper': ['jlc_fab.py', EPAPER, '{out}', '--drc', '--geo'],
    'jlc_fab joystick': ['jlc_fab.py', JOYSTICK, '{out}', '--drc', '--geo'],
    'jlc_fab trackball': ['jlc_fab.py', 'trackball/PMW3610-pogo/PMW3610-pogo.kicad_pcb', '{out}', '--drc', '--geo'],
    'jlc_fab card': ['jlc_fab.py', CARD, '{out}', '--drc', '--geo'],
    'jlc_fab key panel': ['jlc_fab.py', 'boards/ErgoCai_Curved/key_panel/key_panel.kicad_pcb', '{out}', '--drc', '--geo'],
    'jlc_fab e-paper --tht --allow-missing': ['jlc_fab.py', EPAPER, '{out}', '--tht', '--allow-missing'],
    'jlc_fab joystick --rules': ['jlc_fab.py', JOYSTICK, '{out}', '--drc', '--rules', 'boards/ErgoCai_Curved/key/key.kicad_dru'],
    # the boards are at silk_min's minimums, so the defaults change nothing; higher ones give it lines to widen and
    # cut, texts to make higher and bolder, circles to grow and items to list
    'silk_min e-paper': ['silk_min.py', EPAPER, '{out}/out.kicad_pcb'],
    'silk_min e-paper, higher minimums': ['silk_min.py', EPAPER, '{out}/out.kicad_pcb', '--line', '0.2', '--text', '1.2',
                                          '--ratio', '0', '--pad-gap', '0.3'],
    'silk_min card, higher minimums': ['silk_min.py', CARD, '{out}/out.kicad_pcb', '--line', '0.2', '--stroke', '0.2',
                                       '--pad-gap', '0.25'],
}
DATE = re.compile(rb'\d{4}-\d\d-\d\d[T ]\d\d:\d\d:\d\d(?:[+-]\d\d:?\d\d)?')
TMP = re.compile(rb'jlc_fab_\w+')
# the probe rules' items in -jlc-geo (tools/jlc_geo.py's measure, after its DRC)
PROBED = ('copper spacing', 'PTH hole to copper', 'NPTH hole to copper', 'via hole to copper', 'copper to board edge')


def normal(name, data):
    """a file's bytes less what changes from run to run"""
    if name.endswith('.zip'):
        with zipfile.ZipFile(name) as z:
            return b''.join(n.encode() + b'\n' + normal(n, z.read(n)) for n in sorted(z.namelist()))
    data = TMP.sub(b'jlc_fab_', DATE.sub(b'<date>', data))
    if name.endswith('-jlc-geo.json'):
        geo = json.loads(data)
        geo['measured'] = {k: ('probed' if k.startswith(PROBED) else v) for k, v in geo['measured'].items()}
        return json.dumps(geo, sort_keys=True).encode()
    if name.endswith('-jlc-geo.txt'):
        return re.sub(rb'^(  (?:%s)[^:]*):.*$' % b'|'.join(p.encode() for p in PROBED), rb'\1', data, flags=re.M)
    return data


def run(keep, name, tool, *args):
    """{stdout, <file>: sha256} of a run; its files (and what it printed, stdout) into keep/name when keep is a folder"""
    out = tempfile.mkdtemp(prefix='kicad_tools_')
    try:
        r = subprocess.run([sys.executable, '-I', os.path.join(ROOT, 'tools', tool)] + [a.replace('{out}', out) for a in args],
                           cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        if r.returncode:
            sys.exit('%s: %s failed (%d):\n%s' % (name, tool, r.returncode, r.stderr.decode()))
        stdout = r.stdout.replace(out.encode(), b'{out}')
        hashes = {'stdout': hashlib.sha256(stdout).hexdigest()}
        for f in sorted(os.listdir(out)):
            p = os.path.join(out, f)
            hashes[f] = hashlib.sha256(normal(p, open(p, 'rb').read())).hexdigest()
        if keep:
            shutil.copytree(out, os.path.join(keep, name))
            open(os.path.join(keep, name, 'stdout'), 'wb').write(stdout)
        return hashes
    finally:
        shutil.rmtree(out, ignore_errors=True)


def main():
    keep = sys.argv[sys.argv.index('--keep') + 1] if '--keep' in sys.argv else None
    got = {name: run(keep, name, *argv) for name, argv in RUNS.items()}
    if '--save' in sys.argv[1:]:
        json.dump(got, open(RECORD, 'w'), indent=1)
        print('%s: %d runs' % (os.path.relpath(RECORD, ROOT), len(got)))
        return
    want = json.load(open(RECORD))
    differ = 0
    for name in list(want) + [n for n in got if n not in want]:
        w, g = want.get(name, {}), got.get(name, {})
        files = list(w) + [f for f in g if f not in w]
        bad = ['%s %s' % (f, 'not made' if f not in g else 'new' if f not in w else 'differs') for f in files if w.get(f) != g.get(f)]
        print('%s: %s' % (name, ', '.join(bad) if bad else '%d the same' % len(files)))
        differ += len(bad)
    sys.exit(1 if differ else 0)


if __name__ == '__main__':
    main()
