"""mkplan_p4.py (mkplan17.py without the finger keep zones). mkplan_p4.py <out.json> <layers> [--drop IO1,..] [--warm file] [--gnd C14.2,..] [--tmax s] [--seed n] [--extra json]
The router plan for round 17's card (route22.py): round 16's net groups (mkplan.py) less the dropped IOs, plus the
charger's nets (VBAT 0.3 and VBUS 0.3 on the power class, OUT 0.2, the LED and the set resistors' 0.1 nets)."""
import argparse, json
ap = argparse.ArgumentParser()
ap.add_argument('out'); ap.add_argument('layers', type=int)
ap.add_argument('--drop', default=''); ap.add_argument('--warm', default='')
ap.add_argument('--gnd', default=''); ap.add_argument('--tmax', type=int, default=480)
ap.add_argument('--seed', type=int, default=0); ap.add_argument('--passes', type=int, default=4)
ap.add_argument('--max_rip', type=int, default=20); ap.add_argument('--noise', type=float, default=0.0)
ap.add_argument('--bcost', type=float, default=1.2)   # 2 layers: B is the GND plane, so tracks there cost more
ap.add_argument('--extra', default='{}')
ap.add_argument('--early', action='store_true')    # power, SWD and RESET before the IOs (2 layers: they must route)
A = ap.parse_args()
DROP = {d for d in A.drop.split(',') if d}
P = lambda w=0.2: {"w": w}
KEEP = []   # p4: no gold fingers, so no keep zones at the card edge (the header's holes are pads)
if A.layers == 4:
    cost = {"F.Cu": 1.5, "In2.Cu": 1.0, "B.Cu": 1.1}
    fside, bside = {"F.Cu": 1.0, "In2.Cu": 4.0, "B.Cu": 4.0}, {"F.Cu": 4.0, "In2.Cu": 4.0, "B.Cu": 1.0}
else:
    cost = {"F.Cu": 1.0, "B.Cu": A.bcost}
    fside, bside = {"F.Cu": 1.0, "B.Cu": 4.0}, {"F.Cu": 4.0, "B.Cu": 1.0}
Wf = [["IO%d" % k, {"cost": fside}] for k in (44, 43, 41, 39, 37, 35)]
Wb = [["IO%d" % k, {"cost": bside}] for k in (42, 40, 38, 36, 34)]
LOCAL = [["DEC4_6", P()], ["DCC_L3", P()], ["DEC1", P()], ["DECUSB", P()], ["DCCH", P()], ["XL1", {"norip": 1}],
         ["XL2", {"norip": 1}], ["XC1", {"norip": 1}], ["XC2", {"norip": 1}], ["CC1", {}], ["CC2", {}],
         ["USB_D+", {"w": 0.15, "norip": 1}], ["USB_D-", {"w": 0.15, "norip": 1}]]
CHG = [["TS", {}], ["ISET", {}], ["ILIM", {}], ["CHG", {}], ["LED_A", {}], ["VBAT", P(0.3)], ["OUT", P(0.2)]]
S = [["IO%d" % k, {}] for k in range(27, 22, -1)] + [["ADC_BAT", {}]]
N = [["IO%d" % k, {}] for k in range(22, 9, -1)] + [["RESET", {}]]
E = [["SWDIO", {}], ["SWDCK", {}]] + [["IO%d" % k, {}] for k in range(9, 0, -1)]
PWR = [["VSYS", P()], ["VBUS", P(0.3)], ["3V3", P()]]
LATE = [["IO%d" % k, {}] for k in (28, 29, 30, 31, 32, 33)]
if A.early:
    ESS = [x for x in N + E if not x[0].startswith('IO')]
    seq = LOCAL + CHG + PWR + ESS + Wf + Wb + S + [x for x in N + E if x[0].startswith('IO')] + LATE
else:
    seq = LOCAL + CHG + Wf + Wb + S + N + E + PWR + LATE
order = [x for x in seq if x[0] not in DROP]
if A.layers == 2:   # keep USB D+/D- on F so the B layer stays free for the crossings (their pre-routed jumper is short)
    for x in order:
        if x[0] in ('USB_D+', 'USB_D-'):
            x[1] = dict(x[1], cost={"F.Cu": 1.0, "B.Cu": 20.0}, via=5.0)
order += [["GND:" + g, {"w": 0.2}] for g in A.gnd.split(',') if g]
d = {"defaults": {"w": 0.1, "cost": cost, "via": 0.8, "win": 3.0}, "keep": KEEP, "order": order,
     "hist_inc": 1.0, "tmax": A.tmax, "max_rip": A.max_rip, "passes": A.passes, "seed": A.seed, "noise": A.noise}
if A.warm:
    d["warm"] = A.warm
d.update(json.loads(A.extra))
json.dump(d, open(A.out, 'w'), indent=0)
print(A.out, len(order), 'nets', 'IO', sum(1 for n, _ in order if n.startswith('IO')))
