# esdzones.py <plan.json> <card17.json>: with a TVS in the spec (spec['esd']), block USB D+ and D- east of its cathode
# pads (F.Cu, In2.Cu, B.Cu, to past J1's pads), so the router takes each net on to the chip from the TVS's pad and not
# from J1's pads, its jumpers or the stubs to the TVS (route22.py: a net's block zone keeps its own copper usable but
# nothing round it). A no-op without spec['esd'].
import json, sys
plan, card = json.load(open(sys.argv[1])), json.load(open(sys.argv[2]))
esd = card['spec'].get('esd')
if esd:
    px, y1, y2 = esd['pads']                     # the cathodes' column, pad 1's y (D-), pad 2's y (D+)
    jy = card['spec']['usb']['mouth'][1]
    x0, x1 = round(px + 0.3, 4), 11.4            # 0.1 past the pads' east side .. past J1's pads (x 11.28)
    box = {'USB_D-': [x0, round(jy - 0.45, 4), x1, round(jy + 1.05, 4)],
           'USB_D+': [x0, round(jy - 1.05, 4), x1, round(jy + 0.45, 4)]}
    n = 0
    for name, o in plan['order']:
        if name in box:
            o['zones'] = o.get('zones', []) + [{'r': box[name], 'layers': ['F.Cu', 'In2.Cu', 'B.Cu'], 'block': 1}]
            n += 1
    assert n == 2, n
    json.dump(plan, open(sys.argv[1], 'w'), indent=0)
    print('esd zones', box)
