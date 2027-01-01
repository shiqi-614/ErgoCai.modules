# ripusb.py <plan.json>: USB D+/D- no longer "norip" in a mkplan_p4.py plan (fixed, they walled IOs in at the new J1)
import json, sys
p = json.load(open(sys.argv[1]))
for n, o in p['order']:
    if n in ('USB_D+', 'USB_D-'):
        o.pop('norip', None)
json.dump(p, open(sys.argv[1], 'w'), indent=0)
print(sys.argv[1], 'USB D+/D- may be ripped')
