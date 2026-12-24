# e-paper/2.13inch

A GDEY0213B74 panel (2.13 inch, SSD1680) and a WS2812B-Mini status LED, on four M2 standoffs over the keyboard's
18650. The keyboard's cable plugs into EP_J1, a JST SM10B-PASS-TBT (LCSC C495729: surface mount, side entry, no
bosses), on the back at the LED's end, centred, its mouth to that end, so the same board fits the left and the right
half.

v1.2 has EP_J1 where v1.1 (in the history) had EP_FPC2, a 10-pin 0.5 mm FFC socket:

- EP_J1's pad k is on EP_FPC2's pad k's net, its two tabs on GND.
- EP_HDR1 (the DNP test pins) is gone: its pin 9 and its body were where EP_J1's tab and housing go. For tests, crimp a
  PA plug onto Dupont wires.
- R3 is 2.2 mm nearer the board's end, out of the plug's way.
- The F.Cu lines from EP_FPC1 end in vias 0.8 mm apart (y 13.9 to 9.1), each with a B.Cu L to its pad; GPIO_DIN goes
  from pin 2 under the housing to R3. The two GND vias in the new copper's way are gone.

A script made v1.2 from v1.1 and is not kept here: edit the board and the schematic from now on.

The cable: PAP-10V-S housings, SPHD-001T-P0.5 contacts, 22 AWG, flat and without a twist, so the keyboard's pin k
meets EP_J1 pin 11 - k (from the keyboard's pin 1: GND, 3V3, DIN, CLK, CS, DC, RST, BUSY, LED, GND). On the keyboard
it is ErgoCai's B10B-PASK (screen/screen-socket-pa: top entry, on the front) or ErgoCai Curved's carrier's S10B-PASK-2.
On ErgoCai Curved the plug does not go through the e-ink plate's slot: crimp the contacts, pass the wires through,
then push the contacts into the housing.

EP_J1 is 5.7 mm tall, 6.2 with its plug in: the standoffs are 8 mm on ErgoCai and 7 mm on ErgoCai Curved.

The .glb here is a Linux export (KiCad 9.0.2, OpenCascade 7.6: fewer colours); on main the glb workflow
(tools/export_glb.py) writes it again with the macOS app's.
