# spec_p8.py (p8/mkspec_p8.py: p7/spec_p7.py with the antenna on its datasheet land, 0.45 toward the card's end, a pi match at the ground's edge, X1 0.3 up and C1 east of it, every GND stub at a multiple of 45 degrees). spec_p7.py (p7/mkspec_p7.py: p5/spec_p5.py and, with ESD=1, a double TVS on USB D+/D- by J1). spec_p5.py (p5/mkspec_p5.py: p4/spec_p4.py with holes 0.70 / pads 1.10, the outer row routed round the header's
# ends instead of between its holes, a longer tongue, no screw notches). spec_p4.py (p4/mkspec_p4.py: h/spec_h.py with the 2x25 1.27 mm header instead of the M.2 fingers, a 33 mm
# tongue; round 3's pin table). spec_h.py (h/mkspec_h.py: t1/spec_t1.py with the HRO TYPE-C-31-M-12 on the card's face, no slot; JX, JY, C7X, C7Y,
# C7D, R32Y in the environment). spec_t1.py's header:
# spec_t1.py (spec_r3.py, the USB-C sunk 3.2 mm further into the card and 5.5 mm to +y, so that the board's top edge
# can come down to 0.5 mm behind the card's back edge; JX, JY in the environment move it): spec_r3.py's header:
# spec_r3.py: spec_r2.py's card with the mid-mount USB-C for USB 2.0 data (SHOU HAN TYPE-C 16P CB0.8 073, LCSC
# C2906289) instead of the power-only 6P: J1 USB_C_Receptacle_SHOUHAN_TYPE-C-16P-CB0.8 (r3/fp_typec16p.py), its mouth
# where round 2's was (x 21.45), so the cases' plug openings stay; the same shell (8.94 wide, 3.16 high, 0.80 down
# through a 9.24 wide slot), 6.50 long: the slot from 0.60 behind its rear legs (x 14.75) to the tongue's end, the
# tongue's end at x 20.76 (0.26 past the front legs' pads, 0.54 longer than round 2's). USB data back on the chip
# (AD6 D+, AD4 D-); on the card A6-B6 (D+) joined round A7's pad on F.Cu, A7-B7 (D-) through two vias and an In2
# jumper (as round 18's); SBU (A8, B8) open. J1's two SMD GND pads (two contacts each) tied to its rear legs on F.Cu.
# spec_r2.py's header:
# spec_r2.py: spec18.py's card with a mid-mount power-only USB-C (SHOU HAN TYPE-C 6P CB0.8, LCSC C2858273) instead of
# the TYPE-C-31-M-12: J1 USB_C_Receptacle_SHOUHAN_TYPE-C-6P-CB0.8 (fp_typec6p.py), its mouth 1.23 past the tongue's end
# as the old one's; the shell goes down through a slot in the card (9.24 wide, from 0.64 behind its rear legs to the
# tongue's end), flush with the card's other side; the tongue wider (6.5 each side of J1) for the front legs; no USB
# data (D+/D- open on the chip); the two SMD GND pads tied to the rear legs on F.Cu. Its rear legs (11.25 apart) must
# clear the chip's NE corner (x 12.7, y -5.6; courtyard 12.95, -5.35):
#  GEO A: the mouth where the old one's was (x 18.93), J1 1.1 to +y, CC1 and CC2's pull-downs next to the new pads;
#  GEO C: J1 in the middle (y 0), the mouth 1.52 further out (x 20.45), the rear legs past the chip's courtyard, so
#    the slot takes less of the card; C8 (AD23) moves out of the -y rear leg's way;
#  GEO D (default): as C, the mouth 1 mm further out again (x 21.45): 1.55 mm between the chip's NE corner and the
#    -y rear leg for the corner's escapes, and J1's pads 1 mm further from the chip; C8 south of that leg.
# spec18.py's header:
# round 18 (spec17.py with --ext 0 by default): round 17's card on round 16's 50 mm, its -y screw at
# (8.5, -25) again, a nylon M2.5 screw and spacer there (12-18 02:23: a plastic screw, so that the card is short again);
# --ext 5.5 gives round 17's card. Round 17: the M.2 card's full design as data (card17.json). Round 16's card (spec16.py: Nordic Config. 7,
# aQFN73, every part on the front, the chip's escape, the pre-routes) plus:
#  - the BQ24072 charger (ErgoCai.modules battery/BQ24072_charger, same 12 parts and values) on the +y end, which
#    round 16 left empty: USB VBUS -> IN, BAT -> fingers 3 and 5, OUT -> finger 4 (the power board's switch takes OUT
#    back as VSYS on finger 9), the battery divider straight to P0.03 (finger 49 is free);
#  - the -y end 5.5 mm longer with its screw at (8.5, -30.5): the M2.5 head 5.14 mm from the antenna courtyard line (round 16 1.70); past
#    y -26.5 the back edge steps in to x 12.7 so the card still clears the case walls (research 3.4);
#  - --layers 2 (the router's 2-layer runs), --drop (IOs left unconnected), via and RF width options.
# Card frame as card15.json: x from the gold fingers' edge (0) to the back edge (15.2), y along the card (+y = pin 1).
# Run: python3 spec18.py card15.json pins.json card17.json [--ext 0] [--layers 2] [--drop IO31,IO32] [--via 0.35/0.15] [--rf 0.15]
import argparse, json, math, os, re
TP, TM = float(os.environ.get('TP', 16.85)), float(os.environ.get('TM', 16.65))   # the tongue's ends, +y and -y
NP = int(os.environ.get('NP', 9))   # how many of the outer row's 18 signals go round the +y end (the rest round -y)

ap = argparse.ArgumentParser()
ap.add_argument('base')
ap.add_argument('pins')
ap.add_argument('out')
ap.add_argument('--layers', type=int, default=4)
ap.add_argument('--drop', default='')            # IOs left unconnected: their balls NC, their finger pins NC
ap.add_argument('--via', default='0.35/0.15')    # escape / signal via d/drill
ap.add_argument('--gvia', default='0.45/0.2')    # GND via d/drill
ap.add_argument('--rf', type=float, default=0.18)  # RF line width, L5 to R41 and C41. 0.18 is round 16's (45.8 ohm on JLC04081H-3313, rf/cases17.out); the 1.0 mm card is built with --rf 0.33 (50 ohm on JLC04101H-7628)
ap.add_argument('--rf_feed', type=float, default=0.15)  # RF_FEED's width, R41 to the antenna's feed and C42
ap.add_argument('--ext', type=float, default=0)  # how much longer the -y end gets: the screw head 5 mm from the antenna's courtyard
A = ap.parse_args()
base = json.load(open(A.base))
PINS = json.load(open(A.pins))  # aQFN73 ball -> {name, usage} from the product specification
OUT = A.out
LAYERS = A.layers
DROP = {d for d in A.drop.split(',') if d}

CX, CY = 9.2, -9.1  # chip centre, R0: footprint +y (row AD: VBUS, D-, D+) toward the USB, +x (RF) toward the back edge
VIA = dict(zip(('d', 'drill'), map(float, A.via.split('/'))))    # escape / signal vias
GVIA = dict(zip(('d', 'drill'), map(float, A.gvia.split('/'))))  # GND vias

FP = {}
t = open("lib/card18.pretty/Nordic_AQFN-73-1EP_7x7mm_P0.5mm.kicad_mod").read()
for m in re.finditer(r'\(pad\s+"([^"]+)"\s+smd\s+circle\s*\(at ([-\d.]+) ([-\d.]+)', t):
    FP[m.group(1)] = (float(m.group(2)), float(m.group(3)))
assert len(FP) == 73, len(FP)

# ---- IO -> GPIO (ours to choose, in the order the escapes leave the chip so the routes need few crossings) ----
IO = {
    # back side (fp +x, E), south to north: east, up the E margin, round the USB to the far fingers (pins 8..18)
    'IO1': 'P0.10', 'IO2': 'P0.09', 'IO3': 'P1.07', 'IO4': 'P1.06', 'IO5': 'P1.05', 'IO6': 'P1.04',
    'IO7': 'P1.03', 'IO8': 'P1.02', 'IO9': 'P1.01',
    # USB side (fp +y, N), east to west: north, then west to pins 19..50
    'IO10': 'P1.00', 'IO11': 'P0.25', 'IO12': 'P0.24', 'IO13': 'P0.23', 'IO14': 'P0.22', 'IO15': 'P0.21',
    'IO16': 'P0.20', 'IO17': 'P0.19', 'IO18': 'P0.17', 'IO19': 'P0.16', 'IO20': 'P0.15', 'IO21': 'P0.14',
    'IO22': 'P0.13',
    # far side (fp -y, S): under the chip to its NW corner, west to east -> pins 61..49 (all low-frequency pins)
    'IO33': 'P1.10', 'IO32': 'P1.13', 'IO31': 'P1.15', 'IO30': 'P0.02', 'IO29': 'P0.29', 'IO28': 'P0.31',
    'IO27': 'P0.30', 'IO26': 'P0.28', 'IO25': 'P1.14', 'IO24': 'P1.12', 'IO23': 'P1.11', 'ADC_BAT': 'P0.03',
    # finger side (fp -x, W), south to north: straight west, outer row on the front fingers, inner on the back
    'IO44': 'P0.26', 'IO43': 'P0.04', 'IO42': 'P0.27', 'IO41': 'P0.06', 'IO40': 'P0.05', 'IO39': 'P0.08',
    'IO38': 'P0.07', 'IO37': 'P1.09', 'IO36': 'P1.08', 'IO35': 'P0.12', 'IO34': 'P0.11',
}
gpio_ball = {}
for ball, p in PINS.items():
    n = p['name'].split()[0]
    if n.startswith('P'):
        gpio_ball[n] = ball
assert len(set(IO.values())) == len(IO) == 45, len(IO)
assert set(IO) == {'IO%d' % i for i in range(1, 45)} | {'ADC_BAT'}
assert DROP <= set(IO) - {'ADC_BAT'}, DROP - set(IO)
DROPPED_BALLS = {gpio_ball[IO.pop(d)] for d in sorted(DROP)}

CHIPNET = {'B1': '3V3', 'A22': '3V3', 'AD14': '3V3', 'AD23': '3V3', 'W1': '3V3',
           'B7': 'GND', 'F23': 'GND',
           'C1': 'DEC1', 'D23': 'DEC3', 'B5': 'DEC4_6', 'E24': 'DEC4_6', 'B3': 'DCC', 'AB2': 'DCCH',
           'Y2': 'VSYS', 'AD2': 'VBUS', 'AC5': 'DECUSB', 'AD4': 'USB_D-', 'AD6': 'USB_D+',
           'B24': 'XC1', 'A23': 'XC2', 'D2': 'XL1', 'F2': 'XL2', 'H23': 'ANT',
           'AA24': 'SWDCK', 'AC24': 'SWDIO', 'AC13': 'RESET'}
# A18 DEC2 and N24 DEC5 stay open (Config. 7: C13 not mounted; C9 not needed on build code Fxx and later)
for io, g in IO.items():
    assert gpio_ball[g] not in CHIPNET, (io, g)
    CHIPNET[gpio_ball[g]] = io
assert set(CHIPNET) | {'A18', 'N24'} | DROPPED_BALLS == set(FP), set(FP) - set(CHIPNET)

def C(x, y):  # footprint (R0) -> card
    return [round(CX + x, 4), round(CY + y, 4)]
def B(ball):
    return C(*FP[ball])

parts = []
def part(ref, value, fp, at, rot, nets, body, h, colour, **kw):
    d = dict(ref=ref, value=value, fp=fp, at=[round(at[0], 4), round(at[1], 4)], rot=rot, nets=nets, body=body, h=h,
             colour=colour)
    d.update(kw)
    parts.append(d)

# kind: footprint, half pad pitch, body box, height, colour
K = {'C0402': ('C_0402_1005Metric_L', 0.48, [-0.5, 0.5, -0.25, 0.25], 0.5, 'TAN'),
     'L0402': ('L_0402_1005Metric_L', 0.485, [-0.5, 0.5, -0.25, 0.25], 0.5, 'BLACK'),
     'R0402': ('R_0402_1005Metric_L', 0.51, [-0.5, 0.5, -0.25, 0.25], 0.35, 'BLACK'),
     'C0603': ('C_0603_1608Metric_L', 0.775, [-0.8, 0.8, -0.4, 0.4], 0.8, 'TAN'),
     'L0603': ('L_0603_1608Metric_L', 0.7875, [-0.8, 0.8, -0.4, 0.4], 0.8, 'BLACK'),
     'R0603': ('R_0603_1608Metric_L', 0.825, [-0.8, 0.8, -0.4, 0.4], 0.45, 'BLACK'),
     'LED0603': ('LED_0603_1608Metric_L', 0.7875, [-0.8, 0.8, -0.4, 0.4], 0.6, 'RED')}
ROT = {'E': 0, 'W': 180, 'N': 270, 'S': 90}  # direction from pad 1 to pad 2 (N = card +y)
DIR = {'E': (1, 0), 'W': (-1, 0), 'N': (0, 1), 'S': (0, -1)}
def two(ref, value, kind, p1, d, n1, n2):
    fp, h2, body, h, col = K[kind]
    at = (p1[0] + DIR[d][0] * h2, p1[1] + DIR[d][1] * h2)
    part(ref, value, fp, at, ROT[d], {'1': n1, '2': n2}, body, h, col)
    return [round(p1[0] + 2 * DIR[d][0] * h2, 4), round(p1[1] + 2 * DIR[d][1] * h2, 4)]  # pad 2

part('U1', 'nRF52840-QIAA', 'nRF52840_aQFN73_ErgoCai', C(0, 0), 0, {}, [-3.5, 3.5, -3.5, 3.5], 0.85, 'BLACK')
# J1: the footprint's origin in the shell's middle, its mouth at its +y (here +x, at JX + 3.25); the shell 0.80 down
# through the card's slot (z0) and 2.36 up. GEO D only: the mouth at x 21.45 as round 2's
GEO = os.environ.get('GEO', 'D')
assert GEO == 'D', GEO
JX, JY = float(os.environ.get('JX', 14.6)), float(os.environ.get('JY', 0.0))
DX = JX - 18.2  # (t1's name) how far J1's origin is from round 3's, x
MOUTH = round(JX + 3.65, 4)        # the HRO's shell front (fp y 3.65)
TE = round(JX + 2.4, 4)            # the tongue's end: the footprint's board-edge line (its courtyard's front, fp y 2.4)
HX = JX - 15.28                    # how far J1 is from round 18's place (15.28, 0), x
J1 = {'A1': 'GND', 'B12': 'GND', 'B1': 'GND', 'A12': 'GND', 'S1': 'GND', 'A4': 'VBUS', 'B9': 'VBUS', 'B4': 'VBUS',
      'A9': 'VBUS', 'A5': 'CC1', 'B5': 'CC2', 'A6': 'USB_D+', 'B6': 'USB_D+', 'A7': 'USB_D-', 'B7': 'USB_D-'}
part('J1', 'TYPE-C-31-M-12', 'USB_C_Receptacle_HRO_TYPE-C-31-M-12', [JX, JY], 90, J1, [-4.47, 4.47, -3.65, 3.65],
     3.31, 'SHIELD')
def jp(x, y):  # J1's footprint frame -> card (R90: x_c = JX + y, y_c = JY - x)
    return (round(JX + y, 4), round(JY - x, 4))
part('AE1', '2450AT18A100', 'Johanson_2450AT18x100', [13.74, -22.2], 90, {'1': 'RF'}, [-1.6, 1.6, -0.8, 0.8], 1.3,
     'WHITE', nets_after={'1': 'RF_FEED'})

# ---- USB: CC pull-downs west of the receptacle, round 18's places (J1's A5 CC1 at y 1.25, B5 CC2 at y -1.75) ----
two('R1', '5.1k', 'R0402', (9.4 + HX, JY + 1.45), 'W', 'CC1', 'GND')
two('R2', '5.1k', 'R0402', (9.4 + HX, JY - 1.75), 'W', 'CC2', 'GND')

# ---- REG0 (VBUS / VDDH -> DCCH -> L4 -> VDD) north of the chip's NW corner, fed from the pocket exits ----
two('C21', '4.7uF', 'C0603', (9.3 + HX, JY + 2.55), 'N', 'VBUS', 'GND')
two('L4', '10uH', 'L0603', (5.25, -4.0875), 'N', 'DCCH', '3V3')
two('C20', '4.7uF', 'C0402', (6.45, -4.03), 'N', 'DECUSB', 'GND')
two('C6', '4.7uF', 'C0402', (5.25, -1.55), 'N', '3V3', 'GND')
two('C19', '4.7uF', 'C0603', (4.75, -6.725), 'N', 'VSYS', 'GND')
two('C7', '100nF', 'C0402', (float(os.environ.get('C7X', 9.45)), float(os.environ.get('C7Y', -4.92))),
    os.environ.get('C7D', 'N'), '3V3', 'GND')       # AD14
if GEO == 'C':   # J1's -y rear leg (x 13.2-14.9, y -6.1..-5.1) is where C8 was: C8 across, south of it
    two('C8', '100nF', 'C0402', (13.42, -6.95), 'E', '3V3', 'GND')  # AD23, E margin
elif GEO == 'D':  # the leg at x 14.4-16.3 (round 2: 14.2-15.9): C8 across, south of it, 0.36 from the card's edge
    two('C8', '100nF', 'C0402', (13.6, -6.95), 'E', '3V3', 'GND')   # AD23, E margin
else:
    two('C8', '100nF', 'C0402', (14.0, -5.82), 'S', '3V3', 'GND')   # AD23, E margin

# ---- SW corner: B1 VDD, DEC1, DC/DC (DCC -> L2 -> L3 -> DEC4_6), 32.768 kHz ----
two('C14', '1.0uF', 'C0402', (5.85, -13.28), 'S', '3V3', 'GND')
two('C5', '100nF', 'C0402', (6.0, -15.17), 'S', 'DEC1', 'GND')
l2 = two('L2', '10uH', 'L0603', (7.0, -13.41), 'S', 'DCC', 'DCC_L3')
two('L3', '15nH', 'L0402', (7.25, -15.95), 'S', 'DCC_L3', 'DEC4_6')
two('C15', '1.0uF', 'C0402', (8.25, -13.6), 'S', 'DEC4_6', 'GND')
two('C16', '47nF', 'C0402', (8.25, -15.6), 'S', 'DEC4_6', 'GND')
part('X2', '32.768kHz', 'Crystal_SMD_2012-2Pin_2.0x1.2mm_L', [6.55, -18.3], 0, {'1': 'XL1', '2': 'XL2'},
     [-1, 1, -0.6, 0.6], 0.6, 'TIN')
two('C17', '12pF', 'C0402', (5.85, -19.4), 'S', 'XL1', 'GND')
two('C18', '12pF', 'C0402', (7.25, -19.4), 'S', 'XL2', 'GND')

# ---- SE corner: DEC3, A22 VDD, 32 MHz ----
two('C11', '100pF', 'C0402', (12.8, -13.23), 'S', 'DEC3', 'GND')
two('C12', '100nF', 'C0402', (11.3, -13.28), 'S', '3V3', 'GND')
part('X1', '32MHz', 'Crystal_SMD_2016-4Pin_2.0x1.6mm_L', [12.15, -15.7], 0,
     {'1': 'XC2', '2': 'GND', '3': 'XC1', '4': 'GND'}, [-1, 1, -0.8, 0.8], 0.55, 'TIN')
two('C2', '12pF', 'C0402', (10.45, -15.0), 'S', 'XC2', 'GND')
two('C1', '12pF', 'C0402', (13.85, -16.25), 'N', 'XC1', 'GND')    # east of X1, pad 1 level with X1's pad 3

# ---- RF: Config. 7 match (C3 1.0 pF shunt, L1 4.7 nH, C4 1.2 pF shunt, L5 2.2 nH) in two columns east of the chip ----
CA, CB = 13.65, 14.55
NODE1 = -10.35
two('C3', '1.0pF', 'C0402', (CA, NODE1), 'S', 'ANT', 'GND')
n2 = two('L1', '4.7nH', 'L0402', (CB, NODE1), 'S', 'ANT', 'RF_N2')
two('C4', '1.2pF', 'C0402', (CA, -12.2), 'S', 'RF_N2', 'GND')
rf = two('L5', '2.2nH', 'L0402', (CB, -12.2), 'S', 'RF_N2', 'RF')

# ---- BQ24072 charger on the +y end (module BQ24072_charger: USB500 mode, EN2 = GND, EN1 = OUT; ISET 1k = 0.89 A
# max, input-limited to 0.5 A; ILIM 1.5k; TS 10k to VSS without an NTC; CE, TD to GND; PGOOD, TMR open).
# U2 at R0: BAT (west) toward the fingers' side, IN (south) toward the USB, OUT (east), the GND pins tied to the
# exposed pad with short stubs (no via in a pad: the pad reaches the GND vias through pins 5 and 8 and C33).
# The module's references move to the 30s (its C1..C4, R1..R4, RA1, RB1 -> C31..C34, R31..R36; LED1 -> D1) since
# round 16's card already has C1..C4, R1, R2.
UX, UY = 10.5, 15.5
def u2(n):  # pad n of U2 (R0) in card mm
    n = int(n)
    if n <= 4:
        return (UX - 1.5, UY - 0.75 + 0.5 * (n - 1))
    if n <= 8:
        return (UX - 0.75 + 0.5 * (n - 5), UY + 1.5)
    if n <= 12:
        return (UX + 1.5, UY + 0.75 - 0.5 * (n - 9))
    return (UX + 0.75 - 0.5 * (n - 13), UY - 1.5)
U2N = {'1': 'TS', '2': 'VBAT', '3': 'VBAT', '4': 'GND', '5': 'GND', '6': 'OUT', '8': 'GND', '9': 'CHG', '10': 'OUT',
       '11': 'OUT', '12': 'ILIM', '13': 'VBUS', '15': 'GND', '16': 'ISET', '17': 'GND'}
part('U2', 'BQ24072RGT', 'QFN-16_L3.0-W3.0-P0.50-TL-EP_L', (UX, UY), 0, U2N, [-1.5, 1.5, -1.5, 1.5], 0.9, 'BLACK')
two('C33', '4.7uF', 'C0603', (7.6, 15.5), 'N', 'VBAT', 'GND')      # BAT
two('R31', '10K', 'R0603', (7.6, 14.4), 'S', 'TS', 'GND')          # TS
two('R32', '1K', 'R0603', (9.75, float(os.environ.get('R32Y', 12.9))), 'S', 'ISET', 'GND')        # ISET
two('C32', '1uF', 'C0603', (11.25, 12.9), 'E', 'VBUS', 'GND')      # IN
two('R34', '1.5K', 'R0603', (14.4, 14.3), 'S', 'ILIM', 'GND')      # ILIM
two('C31', '4.7uF', 'C0603', (13.3, 15.5), 'N', 'OUT', 'GND')      # OUT
two('R33', '1K', 'R0603', (10.6, 18.9), 'E', 'OUT', 'LED_A')       # LED from OUT
two('D1', 'RED', 'LED0603', (13.4, 20.3), 'W', 'CHG', 'LED_A')  # pad 1 K on CHG (open drain): on while charging
two('R35', '1M', 'R0603', (6.2, 16.7), 'N', 'VBAT', 'ADC_BAT')    # battery divider 1M / 1M + 100 nF
two('C34', '100nF', 'C0603', (7.6, 18.35), 'N', 'ADC_BAT', 'GND')
two('R36', '1M', 'R0603', (6.2, 19.4), 'N', 'ADC_BAT', 'GND')

# ---- pre-routes ----
tracks, vias = [], []
def tr(net, layer, w, *pts):
    tracks.append(dict(net=net, layer=layer, w=w, pts=[[round(x, 4), round(y, 4)] for x, y in pts]))
def via(net, at, kind=VIA):
    vias.append(dict(at=[round(at[0], 4), round(at[1], 4)], net=net, **kind))
NET = lambda ball: CHIPNET[ball]

# inner-row escapes: a 0.1 mm neck from the pad to a via between the inner row and the centre pad
ESC = {}
for ball, (x, y) in FP.items():
    n = CHIPNET.get(ball, '')
    if not (n.startswith('IO') or n in ('RESET', 'ADC_BAT', 'XL1', 'XL2')):
        continue
    if abs(abs(x) - 2.75) > 1e-6 and abs(abs(y) - 2.75) > 1e-6:
        continue
    if abs(abs(x) - 3.25) < 1e-6 or abs(abs(y) - 3.25) < 1e-6:
        continue  # outer row
    if abs(abs(y) - 2.75) < 1e-6:
        v = (x, math.copysign(2.3, y))
    else:
        v = (math.copysign(2.3, x), y)
    if ball == 'AC21':
        v = (1.96, 2.3)
    if ball == 'Y23':
        v = (2.3, 1.96)
    ESC[ball] = v
    tr(n, 'F', 0.1, C(x, y), C(*v))
    via(n, C(*v))
N_INNER_DROP = sum(1 for b_ in DROPPED_BALLS if abs(abs(FP[b_][0]) - 2.75) < 1e-6 or abs(abs(FP[b_][1]) - 2.75) < 1e-6)
assert len(ESC) == 24 - N_INNER_DROP, sorted(ESC)  # 22 GPIO + 2 XL, less the dropped inner-row IOs

# centre pad: the four quarters joined by a GND ring through their centres (every track end lands in a quarter or
# a via); GND vias in the gaps on the east and north side (the corridor under the chip's west half stays free for
# the far side's escapes)
Q = 1.025
for a, c in [((-Q, -Q), (Q, -Q)), ((Q, -Q), (Q, Q)), ((Q, Q), (-Q, Q)), ((-Q, Q), (-Q, -Q))]:
    tr('GND', 'F', 0.6, C(*a), C(*c))
tr('GND', 'F', 0.45, C(0.75, 0), C(1.4, 0))
tr('GND', 'F', 0.45, C(0, 0.75), C(0, 1.4))
for v in [(0.75, 0), (1.4, 0), (0, 0.75), (0, 1.4)]:
    via('GND', C(*v), GVIA)
tr('GND', 'F', 0.15, B('B7'), C(-1.5, -1.6))      # VSS to the centre pad
tr('GND', 'F', 0.15, B('F23'), C(1.6, -1.5))      # VSS_PA to the centre pad

# windows in the back row: ANT (between E24 and J24) and DEC3 (between B24 and E24)
tr('ANT', 'F', 0.15, B('H23'), C(3.0, -1.25), C(3.6, -1.25))
tr('ANT', 'F', 0.2, C(3.6, -1.25), (CA, NODE1), (CB, NODE1))
tr('DEC3', 'F', 0.1, B('D23'), C(3.0, -2.25), [12.8, CY - 2.25], [12.8, -13.23])
tr('DEC4_6', 'F', 0.15, B('E24'), C(3.75, -1.75))
via('DEC4_6', C(3.75, -1.75))
tr('XC1', 'F', 0.1, B('B24'), C(3.25, -3.4), C(2.95, -3.7), [12.15, -16.25], [12.85, -16.25], [13.85, -16.25])
tr('XC2', 'F', 0.1, B('A23'), C(2.7, -3.3), [11.9, -15.15], [11.45, -15.15])
tr('RF_N2', 'F', 0.2, n2, (CB, -12.2), (CA, -12.2))

# NW pocket: DECUSB, DCCH, VDDH and W1's VDD leave north past the corner
tr('DECUSB', 'F', 0.1, B('AC5'), C(-2.125, 2.875), C(-3.2, 2.875), C(-3.2, 3.55))
tr('DCCH', 'F', 0.1, B('AB2'), C(-3.4, 2.5), C(-3.4, 3.55))
tr('VSYS', 'F', 0.1, B('Y2'), C(-2.85, 2.1), C(-3.75, 2.1), [4.75, CY + 2.1], [4.75, -6.725])
tr('3V3', 'F', 0.15, B('W1'), [5.55, -7.5])
via('3V3', [5.55, -7.5])
# SW: DEC1 leaves south between B1 and B3
tr('DEC1', 'F', 0.1, B('C1'), C(-2.875, -2.55), C(-2.875, -3.75))

# B5 DEC4 and the DC/DC: B3 -> L2 straight down
tr('DCC', 'F', 0.15, B('B3'), C(-2.5, -3.6), [7.0, -13.41])

# RF: L5 -> R41 (A.rf: on JLC04101H-7628 0.2104 mm to the In1 plane, 0.33 mm for 50 ohm), then RF_FEED -> the antenna's
# feed (A.rf_feed), most of it over the antenna's clearance
feed = [13.74, -20.5]
PA, PB = -17.2, -18.16   # the match's two nodes (C41's and C42's pad 1), x 13.6; R41 from (CB, PA) to (CB, PA - 1.02)
tr('RF', 'F', A.rf, rf, (CB, PA))
tr('RF_FEED', 'F', A.rf_feed, (CB, PA - 1.02), (CB, -19.29), (feed[0], -20.1), feed)

# USB: J1's pads 0.85 long from x 13.65 (card), 0.5 pitch: D- B7 (y 0.75), D+ A6 (0.25), D- A7 (-0.25), D+ B6 (-0.75).
# D+ joined west of them round A7's pad on F.Cu, D- through two vias (0.40 west of the pads) and a jumper on In2
# underneath (round 18's, moved with the pads); the router takes both nets on to the chip (AD6, AD4).
# round 18's D+/D- jumpers (spec18.py) moved with J1: D+ round A7's pad on F.Cu, D- through two vias and an In2 jumper
J = lambda x, y: (x + HX, y + JY)
tr('USB_D+', 'F', 0.15, J(10.6, 0.25), J(9.75, 0.25), J(9.75, -0.75), J(10.6, -0.75))
tr('USB_D-', 'F', 0.15, J(10.6, -0.25), J(10.15, -0.25))
tr('USB_D-', 'F', 0.15, J(10.6, 0.75), J(10.15, 0.75))
via('USB_D-', J(10.15, -0.25))
via('USB_D-', J(10.15, 0.75))
tr('USB_D-', 'In2' if LAYERS == 4 else 'B', 0.15, J(10.15, -0.25), J(10.15, 0.75))
# J1's SMD GND pads (A1/B12 at fp x -3.25, A12/B1 at 3.25) to its rear legs (fp x -/+4.32; plated, on the In1 plane)
tr('GND', 'F', 0.3, jp(-3.25, -3.8), jp(-4.32, -3.8))
tr('GND', 'F', 0.3, jp(3.25, -3.8), jp(4.32, -3.8))
# USBBRIDGE=1: J1's two VBUS pad pairs (A4/B9, A9/B4) joined on F.Cu under its shell, as the router joined them
if os.environ.get('USBBRIDGE') == '1':
    tr('VBUS', 'F', 0.3, (JX - 3.5, JY + 2.45), (JX - 3.05, JY + 2.0), (JX - 3.05, JY - 2.0), (JX - 3.5, JY - 2.45))

# charger: BAT pins and OUT pins joined to their caps, the GND pins to the exposed pad, two GND vias north
bx, by = u2(2)
tr('VBAT', 'F', 0.3, (7.6, 15.5), (8.45, 15.5))
tr('VBAT', 'F', 0.25, (8.45, 15.5), (8.7, u2(2)[1]), (9.1, u2(2)[1]))
tr('VBAT', 'F', 0.25, (8.45, 15.5), (8.7, u2(3)[1]), (9.1, u2(3)[1]))
tr('OUT', 'F', 0.3, (13.3, 15.5), (12.55, 15.5))
tr('OUT', 'F', 0.25, (12.55, 15.5), (12.3, u2(11)[1]), (11.9, u2(11)[1]))
tr('OUT', 'F', 0.25, (12.55, 15.5), (12.3, u2(10)[1]), (11.9, u2(10)[1]))
tr('GND', 'F', 0.2, (u2(4)[0] - 0.4, u2(4)[1]), (8.0, 16.75))                  # CE -> C33's GND pad
tr('GND', 'F', 0.2, (u2(4)[0] + 0.3, u2(4)[1]), (UX - 0.7, u2(4)[1]))          # CE -> exposed pad
tr('GND', 'F', 0.2, (u2(5)[0], u2(5)[1] - 0.3), (u2(5)[0], UY + 0.7))          # EN2
tr('GND', 'F', 0.2, (u2(8)[0], u2(8)[1] - 0.3), (u2(8)[0], UY + 0.7))          # VSS
tr('GND', 'F', 0.2, (u2(15)[0], u2(15)[1] + 0.3), (u2(15)[0], UY - 0.7))       # TD
for n in ('5', '8'):
    tr('GND', 'F', 0.2, (u2(n)[0], u2(n)[1] + 0.3), (u2(n)[0], UY + 2.45))
    via('GND', (u2(n)[0], UY + 2.45), GVIA)

spec = dict(base)
for k in ('parts', 'antenna', 'chipArea', 'outline'):
    spec.pop(k, None)
# header pins (round 3's table): odd = outer row (x 1.665), even = inner row (x 2.935), pin 1 at y +15.24
HDR = ['GND', 'VBAT', 'OUT', 'VBAT', 'RESET', 'VSYS', 'GND', 'IO7', 'IO8', 'IO9', 'IO10', 'IO11', 'SWDCK', 'IO12',
       'SWDIO', 'IO13', 'GND', 'IO14', 'IO15', 'IO16', 'IO17', 'IO18', 'GND', 'IO19', 'IO20', 'IO21', 'IO22', 'IO23',
       'IO24', 'IO25', 'IO26', 'IO27', 'IO28', 'IO29', 'GND', 'IO30', 'IO34', 'IO35', 'IO36', 'IO37', 'IO38', 'IO39',
       'IO40', 'IO41', 'GND', 'IO42', 'IO43', 'IO44', 'GND', '3V3']
assert len(HDR) == 50
pins = {str(n + 1): v for n, v in enumerate(HDR)}
assert not DROP & set(HDR), DROP & set(HDR)
assert {v for v in HDR if v.startswith('IO')} == set(k for k in IO if k.startswith('IO')), set(k for k in IO if k.startswith('IO')) ^ {v for v in HDR if v.startswith('IO')}
spec['pins'] = pins
spec['header'] = dict(fp='PinHeader_2x25_P1.27_Card', part='XKB X1321WV-2x25J-C30D23', lcsc='C2881807', rows=[1.665, 2.935],
                      pitch=1.27, pin1_y=15.24, drill=0.70, pad=1.10, plastic=[0.6, 4.0, -15.875, 15.875], plastic_h=1.0,
                      pin_mate=3.0, pin_tail=2.3, pin_sq=0.4)
for k in ('fingers', 'key', 'neck', 'shoulder', 'inner', 'corner'):
    spec.pop(k, None)
# the outer row's signal pins (odd, x 1.665): nothing passes between two of the header's holes (0.57 apart; JLCPCB
# wants 0.28 from a PTH hole on the outer layers, 0.3 inside), so each leaves toward the tip (-x) to a lane along it,
# runs to the header's nearer end and round it, then fans out: back toward the header's middle, 0.3 apart at x FX
# (x 3.75 .. 4.65, right of the inner row's pads), to |y| RYE, where the router takes over (the router keeps 0.12 from
# other copper, so the ends must be further apart than the 0.2 lanes). Per end, the pins nearest the end
# take the innermost lanes, the layers by turns, so each layer's tracks nest without crossing. At the +y end OUT
# (pin 3, the nearest) is alone on F and goes on +x toward the charger: it crosses nothing there, as VBAT's pins
# 2 and 4 leave +x on F too; the others there take In2 and B and head back -y, toward the chip. At the -y end the
# three layers by turns (F, In2, B). Lanes:
# x 0.9 .. 0.3 (0.165 from the outer pads, 0.25 from the tip), |y| 15.95 .. 16.55 (0.31 from the end holes, 0.11 from
# their pads); the corners round the ends cut at 45 deg (the outermost by 0.25, inside the tip's r 0.5 corner),
# nested 0.2 apart.
LANE_X = [0.9, 0.7, 0.5, 0.3]
LANE_Y = [15.95, 16.15, 16.35, 16.55]
CHAMF = [max(0.0, round(0.25 - (3 - i) * 0.2 * (2 - 2 ** 0.5), 4)) for i in range(4)]
FX = [3.75, 4.05, 4.35, 4.65]
RYE = 15.6
RLP = ['In2', 'B'] if LAYERS == 4 else ['B']
RLM = ['F', 'In2', 'B'] if LAYERS == 4 else ['F', 'B']
XO = 4.0   # OUT's end on F, pointing +x
outer = [n for n in range(1, 51, 2) if pins[str(n)] != 'GND']
assert len(outer) == 18, outer
ends = {1: outer[:NP], -1: outer[NP:][::-1]}   # +y end: pin 3 first (nearest it); -y end: pin 47 first
RIVER = {}
for s, ns in ends.items():
    if s > 0:
        assert pins[str(ns[0])] == 'OUT', ns
        lay = [('F', 0)] + [(RLP[r % len(RLP)], r // len(RLP)) for r in range(len(ns) - 1)]
    else:
        lay = [(RLM[r % len(RLM)], r // len(RLM)) for r in range(len(ns))]
    for (L, i), n in zip(lay, ns):
        assert i < 4, (s, ns)
        k = (n + 1) // 2
        y0 = 15.24 - 1.27 * (k - 1)
        x, Y, b = LANE_X[i], s * LANE_Y[i], CHAMF[i]
        end = [(XO, Y)] if pins[str(n)] == 'OUT' else [(FX[i], Y), (FX[i], s * RYE)]
        pts = [(1.665, y0), (x + 0.2, y0), (x, y0 + s * 0.2), (x, Y - s * b), (x + b, Y)] + end
        tr(pins[str(n)], L, 0.1, *[p for j, p in enumerate(pts) if j == 0 or p != pts[j - 1]])
        RIVER[pins[str(n)]] = dict(pin=n, end=s, layer=L, lane=i)
    top = max(i for _, i in lay)
    assert LANE_Y[top] + 0.3 <= (TP if s > 0 else TM) + 1e-9, ('lane', top, 'past the tongue end', s)
# the -y end: EXT longer, the screw at its new end, the back edge in to x 12.7 past y -26.5 (r 0.5 fillets)
YE = -25 - A.ext
s2 = 0.5 ** 0.5
edges = spec['edges']
k0 = next(i for i, e in enumerate(edges) if e.get('line') == [[15.2, -5.85], [15.2, -24]])
k1 = next(i for i, e in enumerate(edges) if e.get('line') == [[5.2, -24], [5.2, -11.5]])
def R(*p):
    return [round(p[0], 4), round(p[1], 4)]
new = [{'line': [R(15.2, -5.85), R(15.2, -25.5)]},
       {'arc': [R(15.2, -25.5), R(14.7 + 0.5 * s2, -25.5 - 0.5 * s2), R(14.7, -26.0)]},
       {'line': [R(14.7, -26.0), R(13.2, -26.0)]},
       {'arc': [R(13.2, -26.0), R(13.2 - 0.5 * s2, -26.5 + 0.5 * s2), R(12.7, -26.5)]},
       {'line': [R(12.7, -26.5), R(12.7, YE + 1)]},
       {'arc': [R(12.7, YE + 1), R(11.7 + s2, YE + 1 - s2), R(11.7, YE)]},
       {'line': [R(11.7, YE), R(10.25, YE)]},
       {'arc': [R(10.25, YE), R(8.5, YE + 1.75), R(6.75, YE)]},
       {'line': [R(6.75, YE), R(6.2, YE)]},
       {'arc': [R(6.2, YE), R(6.2 - s2, YE + 1 - s2), R(5.2, YE + 1)]},
       {'line': [R(5.2, YE + 1), R(5.2, -11.5)]}]
if A.ext > 0:
    spec['edges'] = edges[:k0] + new + edges[k1 + 1:]
    spec['screws'] = [dict(s, y=YE) if s['y'] < 0 else s for s in spec['screws']]
    spec['ext'] = dict(y_end=YE, step_y=-26.5, step_x=12.7, note='round 17: -y end longer, screw away from the antenna')
else:
    # round 18 (--ext 0): round 15's and 16's -y end, the screw at (8.5, -25), a nylon screw and spacer there (12-18 02:23)
    spec['ext'] = dict(y_end=YE, note='round 18: -y end as round 16, nylon screw and spacer at the antenna end')
# the tongue and the slot: J1's legs 11.24 apart (pads 1.1 wide) on the tongue, 0.33 from its sides; the slot 9.24
# wide, from 0.60 behind the rear legs (x JX - 2.85) to the tongue's end, r 0.4 in its inner corners
TY0, TY1 = round(JY - 5.35, 4), round(JY + 5.35, 4)
s2r = 0.5 * s2
i15 = next(i for i, e in enumerate(spec['edges']) if e.get('line') == [[15.2, 24], [15.2, 5.85]])
i24 = next(i for i, e in enumerate(spec['edges']) if e.get('line') == [[15.2, -5.85], [15.2, -24]])
assert i24 - i15 == 9, (i15, i24)
tongue = [{'line': [[15.2, 24], R(15.2, TY1 + 0.5)]},
          {'arc': [R(15.2, TY1 + 0.5), R(15.7 - s2r, TY1 + 0.5 - s2r), R(15.7, TY1)]},
          {'line': [R(15.7, TY1), R(TE - 0.5, TY1)]},
          {'arc': [R(TE - 0.5, TY1), R(TE - 0.5 + s2r, TY1 - 0.5 + s2r), R(TE, TY1 - 0.5)]},
          {'line': [R(TE, TY1 - 0.5), R(TE, TY0 + 0.5)]},
          {'arc': [R(TE, TY0 + 0.5), R(TE - 0.5 + s2r, TY0 + 0.5 - s2r), R(TE - 0.5, TY0)]},
          {'line': [R(TE - 0.5, TY0), R(15.7, TY0)]},
          {'arc': [R(15.7, TY0), R(15.7 - s2r, TY0 - 0.5 + s2r), R(15.2, TY0 - 0.5)]},
          {'line': [R(15.2, TY0 - 0.5), [15.2, -24]]}]
spec['edges'] = spec['edges'][:i15] + tongue + spec['edges'][i24 + 1:]
spec['tongue'] = dict(x=15.2, end=TE, y0=TY0, y1=TY1, r=0.5)
spec['usb'] = dict(part='J1', mouth=[MOUTH, JY], power_only=False, usb2=True, geo=GEO)
# the plug's room (Dwgs.User) as round 15's (5.37 behind the old J1's middle to 2.05 past its mouth) moved with the
# mouth, 5.75 to each side (the curved case's wall slot is this and 1 mm round it; the tongue, 6.5 out, can reach in)
spec['plugRoom'] = dict(spec['plugRoom'], at=[round(spec['plugRoom']['at'][0] + MOUTH - 18.93, 4), JY],
                        rect=[-5.75, 5.75, -5.37, round(5.7 - DX, 4)])
spec['length'] = round(25 - YE, 3)
spec['antenna'] = [8.7, 15.2, YE, -18.5]
rule_areas = [dict(name='antenna', pts=[[8.7, YE - 1], [15.7, YE - 1], [15.7, -18.5], [8.7, -18.5]],
                   rule=dict(tracks=True, vias=False, pads=True, pour=False, footprints=True))]
for s in spec['screws']:
    rule_areas.append(dict(name='screw', pts=[[round(s['x'] + s['keep'] * math.cos(2 * math.pi * i / 48), 4),
                                               round(s['y'] + s['keep'] * math.sin(2 * math.pi * i / 48), 4)]
                                              for i in range(48)],
                           rule=dict(tracks=False, vias=False, pads=False, pour=False, footprints=True)))
CU = ['F', 'In1', 'In2', 'B'] if LAYERS == 4 else ['F', 'B']
for a in rule_areas:
    a['layers'] = CU
# the header's tongue: x 0..5.2, y -16.5..16.5 (31.75 + 0.625 each end), r 0.5 at its four corners
E = spec['edges']
j0 = next(i for i, e in enumerate(E) if e.get('line') == [[5.2, 11.5], [5.2, 24]])
j1 = next(i for i, e in enumerate(E) if e.get('line') == [[5.2, -24], [5.2, -11.5]])
assert j0 == 9 and j1 == len(E) - 5, (j0, j1, len(E))
a2 = 0.5 - 0.5 * s2
tip = [{'line': [R(0, -TM + 0.5), R(0, TP - 0.5)]},
       {'arc': [R(0, TP - 0.5), R(a2, TP - a2), R(0.5, TP)]},
       {'line': [R(0.5, TP), R(4.7, TP)]},
       {'arc': [R(4.7, TP), R(4.7 + 0.5 * s2, TP + a2), R(5.2, TP + 0.5)]},
       {'line': [R(5.2, TP + 0.5), [5.2, 24]]}]
back = [{'line': [[5.2, -24], R(5.2, -TM - 0.5)]},
        {'arc': [R(5.2, -TM - 0.5), R(4.7 + 0.5 * s2, -TM - a2), R(4.7, -TM)]},
        {'line': [R(4.7, -TM), R(0.5, -TM)]},
        {'arc': [R(0.5, -TM), R(a2, -TM + a2), R(0, -TM + 0.5)]}]
E = tip + E[j0 + 1:j1] + back
# no screw notches at the card's ends (round 5: the card is held by its 50 pins): line, notch, line -> one line
for s in (1, -1):
    i = next(k for k, e in enumerate(E) if 'arc' in e and abs(e['arc'][1][0] - 8.5) < 1e-9 and abs(e['arc'][1][1] - s * 23.25) < 1e-9)
    a, b = E[i - 1]['line'], E[i + 1]['line']
    assert a[1] == E[i]['arc'][0] and b[0] == E[i]['arc'][2] and a[0][1] == a[1][1] == b[0][1] == b[1][1] == s * 25, (a, E[i], b)
    E = E[:i - 1] + [{'line': [a[0], b[1]]}] + E[i + 2:]
spec['edges'] = E
spec['screws'] = []
rule_areas = [a for a in rule_areas if a['name'] != 'screw']
spec['header_tongue'] = dict(x0=0, x1=5.2, y0=-TM, y1=TP, r=0.5)
spec['river'] = dict(lane_x=LANE_X, lane_y=LANE_Y, chamfer=CHAMF, fan_x=FX, end_y=RYE, out_end_x=XO, nets=RIVER)
# no copper pour on the outer layers over the header's tongue (the fill pinched round its pads and the tracks
# leaving them; the GND pins reach the In1 plane through their holes)
rule_areas.append(dict(name='header', pts=[[-0.5, R(0, -TM - 0.2)[1]], [5.2, R(0, -TM - 0.2)[1]], [5.2, R(0, TP + 0.2)[1]], [-0.5, R(0, TP + 0.2)[1]]],
                       rule=dict(tracks=True, vias=True, pads=True, pour=False, footprints=True), layers=[CU[0], CU[-1]]))
board_box = [[-0.5, YE - 1.5], [18.5, YE - 1.5], [18.5, 26], [-0.5, 26]]
zones = [dict(name='GND_' + L, pts=board_box, layers=[L], net='GND', prio=0, clearance=0.15, minw=0.15) for L in CU]
texts = [dict(text='ErgoCai nRF52840', at=[9.5, 14.5], rot=90, size=1.0, thick=0.15, layer='B.SilkS')]

# ---- ESD=1: a double TVS on USB D+/D- (Nexperia PESD5V0X2UMYL; pads 1 and 2 the two diodes' cathodes, 3 their
# common anode), turned 180 so that its cathode pads face J1's: the upper (pad 1) on D-, the lower (pad 2) on D+.
# Both are reached from J1 on F.Cu with no via (TI SLVA680A 2.1, 2.3): D- from B7's stub, on west past its via and a
# 45-degree step down into pad 1; D+ from the jumper's vertical, west at pad 2's level. The anode goes west to a GND via
# (GVIA) 0.5 from its pad's middle (SLVA680A 2.4: a via right by the ground pin). The router takes each net on to the
# chip from the TVS's pad (p7/esdzones.py blocks both nets east of it), so the TVS sits between J1 and the chip.
# Placed last and loaded from its own folder ('lib', make_p4.py), so the other parts keep their UUIDs and their order.
if os.environ.get('ESD') == '1':
    EX, EY = round(8.98 + HX, 4), round(JY + 0.3, 4)    # its middle: 0.3 above J1's middle, its courtyard 0.33 off J1's
    part('D2', 'PESD5V0X2UMYL', 'SOT-883_L', [EX, EY], 180, {'1': 'USB_D-', '2': 'USB_D+', '3': 'GND'},
         [-0.5, 0.5, -0.3, 0.3], 0.5, 'BLACK', lib='/w/lib/esd.pretty')
    PX = round(EX + 0.35, 4)                           # the cathodes' column: pad 1 at EY + 0.225, pad 2 at EY - 0.225
    tr('USB_D-', 'F', 0.15, J(10.15, 0.75), (PX + 0.225, JY + 0.75), (PX, EY + 0.225))
    tr('USB_D+', 'F', 0.15, J(9.75, EY - 0.225 - JY), (PX, EY - 0.225))
    tr('GND', 'F', 0.3, (EX - 0.35, EY), (EX - 0.85, EY))
    via('GND', (EX - 0.85, EY), GVIA)
    spec['esd'] = dict(part='D2', at=[EX, EY], pads=[PX, round(EY + 0.225, 4), round(EY - 0.225, 4)],
                       nets={'1': 'USB_D-', '2': 'USB_D+', '3': 'GND'}, lcsc='C552596')

# ---- the antenna's pi match (Johanson 2450AT18A100's layout: shunt, series, shunt at the ground's edge, the feed pad
# 1.6 past it): R41 (0 ohm, fitted) in series on the feed's column; C41 (the chip's side) and C42 (the antenna's side)
# west of it, each from its node to a GND via (GVIA) 0.64 west of its GND pad's middle; both not fitted (DNP) until
# a measurement on the finished card says what they should be. C42's GND pad ends 0.03 inside the ground's edge, C41's
# courtyard 0.05 below X1's. Placed last (after D2), so the other parts keep their UUIDs and their order.
two('R41', '0R', 'R0402', (CB, PA), 'S', 'RF', 'RF_FEED')
two('C41', 'DNP', 'C0402', (13.6, PA), 'W', 'RF', 'GND')
parts[-1]['dnp'] = True
two('C42', 'DNP', 'C0402', (13.6, PB), 'W', 'RF_FEED', 'GND')
parts[-1]['dnp'] = True
tr('RF', 'F', A.rf, (CB, PA), (13.6, PA))
tr('RF_FEED', 'F', A.rf_feed, (CB, PB), (13.6, PB))
for y_ in (PA, PB):
    tr('GND', 'F', 0.3, (12.64, y_), (12.0, y_))
    via('GND', (12.0, y_), GVIA)
# every GND stub at a multiple of 45 degrees, as the card's other tracks (post16.py's search otherwise steps by 22.5)
spec['stub_step_deg'] = 45
spec['match'] = dict(parts=dict(R41='0R', C41='DNP', C42='DNP'), nodes=[[13.6, PA], [13.6, PB]], series=[[CB, PA], [CB, round(PA - 1.02, 4)]],
                     ground_edge=-18.5, feed_pad=feed, note='pi match at the ground edge: R41 fitted, C41 and C42 not fitted')

json.dump(dict(spec=spec, layers=LAYERS, chip=dict(at=[CX, CY], rot=0, nets=CHIPNET, io=IO), parts=parts,
               tracks=tracks, vias=vias, rule_areas=rule_areas, zones=zones, texts=texts, via=VIA, gvia=GVIA,
               esc={k: C(*v) for k, v in ESC.items()}, drop=sorted(DROP)),
          open(OUT, 'w'), indent=1)
print('parts', len(parts), 'tracks', len(tracks), 'vias', len(vias), 'layers', LAYERS, 'IO', sum(1 for k in IO if k.startswith('IO')),
      'drop', sorted(DROP))
