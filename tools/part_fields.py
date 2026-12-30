#!/usr/bin/env python3
# Writes each part's order data into a board's footprints, or a schematic's symbols, from a parts file: its LCSC
# number as the hidden field "LCSC Part" (the field the modules' boards carry, which JLCPCB's BOM column
# "JLCPCB Part #" takes; tools/jlc_fab.py reads it), and any other fields the part names, e.g. the placement
# corrections tools/jlc_fab.py reads ("FT Rotation Offset", "FT Position Offset", as JLCPCB's Fabrication Toolkit).
# - The parts file (JSON): {"parts": [{"lcsc": "C1547", "value": "12pF", "footprint": "C_0402_1005Metric",
#   "refs": ["C1", "C2"], "fields": {"FT Rotation Offset": "90"}, ...}]}. "value" and "footprint" (the footprint's
#   name, without its library) are checked against each part; other keys (category, part, note) are for people.
# - Every part listed must be in the file with that value and footprint, and every part that goes into the BOM (not
#   DNP, not excluded from the BOM, not board-only; in a schematic: on the board too) must have an LCSC number
#   afterwards; otherwise nothing is written.
# - A field already there is given the new value; a new field is a copy of the part's own hidden "Description"
#   field (or "Datasheet", "Footprint") with the new name, value and, on a board, a UUID derived from the
#   footprint's, so the same input gives the same file. Text in, text out: KiCad isn't needed, and the rest of the
#   file stays as it was, byte for byte.
# usage: python3 tools/part_fields.py <parts.json> <in.kicad_pcb|in.kicad_sch> <out> [--check]
#   --check: only report what would change (exit 1 if anything would)
import argparse
import json
import re
import sys
import uuid

LCSC = 'LCSC Part'
TEMPLATES = ('Description', 'Datasheet', 'Footprint')


def children(t, s, e):
    """[(start, end)] of the lists directly inside the list t[s:e] (s at its '(', e past its ')')."""
    out, depth, i, start = [], 0, s, None
    while i < e:
        c = t[i]
        if c == '"':
            i += 1
            while t[i] != '"':
                i += 2 if t[i] == '\\' else 1
        elif c == '(':
            depth += 1
            if depth == 2:
                start = i
        elif c == ')':
            if depth == 2:
                out.append((start, i + 1))
            depth -= 1
        i += 1
    return out


def head(t, span):
    """The list's name and its string atoms right after it: '(property "A" "B" ...' -> ('property', ['A', 'B'])."""
    m = re.match(r'\((\w+)((?:\s+"(?:[^"\\]|\\.)*")*)', t[span[0]:span[1]])
    return m.group(1), [re.sub(r'\\(.)', r'\1', s) for s in re.findall(r'"((?:[^"\\]|\\.)*)"', m.group(2))]


def quote(s):
    return '"' + s.replace('\\', '\\\\').replace('"', '\\"') + '"'


def items(t, kind):
    """Each footprint (board) or symbol (schematic): its span, reference, value, footprint name, whether it goes into
    the BOM, uuid, and its properties {name: (span, value)} in file order."""
    root = (t.index('('), len(t.rstrip()))
    out = []
    for sp in children(t, *root):
        name, atoms = head(t, sp)
        if name != kind:
            continue
        props, flags, attrs, uid, fpname = {}, {}, '', None, atoms[0] if atoms else ''
        for c in children(t, *sp):
            cn, ca = head(t, c)
            body = t[c[0]:c[1]]
            if cn == 'property' and len(ca) >= 2:
                props[ca[0]] = (c, ca[1])
            elif cn == 'attr':
                attrs = body
            elif cn == 'uuid' and ca:
                uid = ca[0]
            elif cn in ('in_bom', 'on_board', 'dnp'):
                flags[cn] = body.split()[1].rstrip(')')
            elif cn == 'lib_id' and ca:
                fpname = ca[0]
        if kind == 'footprint':
            bom = not re.search(r'\b(dnp|exclude_from_bom|board_only)\b', attrs)
        else:
            fpname = props.get('Footprint', (None, ''))[1]
            bom = flags.get('in_bom', 'yes') == 'yes' and flags.get('dnp', 'no') == 'no' and \
                flags.get('on_board', 'yes') == 'yes' and fpname != ''
        out.append(dict(span=sp, ref=props.get('Reference', (None, ''))[1], value=props.get('Value', (None, ''))[1],
                        fp=fpname.split(':')[-1], bom=bom, uuid=uid, props=props))
    return out


def line_start(t, i):
    return t.rfind('\n', 0, i) + 1


def main():
    ap = argparse.ArgumentParser(description="Write the parts' LCSC numbers (and other fields) into a board or schematic.")
    ap.add_argument('parts')
    ap.add_argument('src')
    ap.add_argument('out', nargs='?')
    ap.add_argument('--check', action='store_true')
    a = ap.parse_args()
    if not a.check and not a.out:
        ap.error('an output file, or --check')
    kind = 'footprint' if a.src.endswith('.kicad_pcb') else 'symbol'
    t = open(a.src, encoding='utf-8').read()
    found = {it['ref']: it for it in items(t, kind)}
    want, errors = {}, []
    for p in json.load(open(a.parts, encoding='utf-8'))['parts']:
        fields = dict(p.get('fields', {}))
        fields[LCSC] = p['lcsc']
        for ref in p['refs']:
            it = found.get(ref)
            if it is None:
                errors.append(f'{ref}: not in {a.src}')
                continue
            for k in ('value', 'footprint'):
                have = it['value'] if k == 'value' else it['fp']
                if k in p and p[k] != have:
                    errors.append(f'{ref}: {k} is {have!r}, the parts file says {p[k]!r}')
            if ref in want:
                errors.append(f'{ref}: listed twice')
            want[ref] = fields
    for ref, it in sorted(found.items()):
        if it['bom'] and not want.get(ref, {}).get(LCSC) and not it['props'].get(LCSC, (None, ''))[1]:
            errors.append(f'{ref}: in the BOM ({it["value"]}, {it["fp"]}) but no LCSC number')
    if errors:
        sys.exit('\n'.join(errors))
    edits, changed = [], []   # (start, end, text): replace t[start:end]
    for ref, fields in want.items():
        it = found[ref]
        for name, value in fields.items():
            old = it['props'].get(name)
            if old is not None:
                if old[1] != value:
                    sp = old[0]
                    h = re.match(r'\(property\s+"(?:[^"\\]|\\.)*"\s+"(?:[^"\\]|\\.)*"', t[sp[0]:sp[1]])
                    edits.append((sp[0], sp[0] + h.end(), f'(property {quote(name)} {quote(value)}'))
                    changed.append(f'{ref}: {name} {old[1]} -> {value}')
                continue
            tpl = next((it['props'][n][0] for n in TEMPLATES if n in it['props']), None)
            if tpl is None:
                sys.exit(f'{ref}: no hidden field to copy ({", ".join(TEMPLATES)})')
            blk = t[tpl[0]:tpl[1]]
            blk = re.sub(r'^\(property\s+"(?:[^"\\]|\\.)*"\s+"(?:[^"\\]|\\.)*"', lambda m: f'(property {quote(name)} {quote(value)}', blk)
            if kind == 'footprint':
                if '(hide yes)' not in blk:
                    sys.exit(f'{ref}: its {head(t, tpl)[1][0]} field is not hidden')
                new = str(uuid.uuid5(uuid.NAMESPACE_OID, f'{it["uuid"]}/{name}'))
                blk = re.sub(r'\(uuid "[^"]*"\)', f'(uuid "{new}")', blk)
            elif '(hide yes)' not in blk:
                sys.exit(f'{ref}: its {head(t, tpl)[1][0]} field is not hidden')
            last = max(sp for sp, _ in it['props'].values())
            indent = t[line_start(t, tpl[0]):tpl[0]]
            edits.append((last[1], last[1], '\n' + indent + blk))
            changed.append(f'{ref}: {name} {value} (new)')
    for s, e, text in sorted(edits, reverse=True):
        t = t[:s] + text + t[e:]
    print(f'{a.src}: {len(changed)} field(s) {"to change" if a.check else "written"}' +
          ''.join(f'\n  {c}' for c in sorted(changed)))
    if a.check:
        sys.exit(1 if changed else 0)
    open(a.out, 'w', encoding='utf-8').write(t)


if __name__ == '__main__':
    main()
