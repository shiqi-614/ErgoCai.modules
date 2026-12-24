# oled

Two OLED screen modules for ErgoCai's screen socket, in place of the e-paper one (e-paper/2.13inch), on its board
outline and on four M2 standoffs on the case's top plate (holes 23.3 x 68 mm apart):

- 0.96inch: an X096-2864KSWPG01-H30 panel (SSD1315, 128 x 64), its charge pump on the panel.
- 2.23inch: an X223-2832ALBCG02-C24 panel (SSD1305, 128 x 32), its 12 V from U1 (TLV61046A) on the board. The panel's
  FPC folds under the glass, goes down the slot and into OL_FPC2 on the back.

The keyboard's cable plugs into OL_J1, a JST SM10B-PASS-TBT (LCSC C495729: surface mount, side entry, no bosses), on
the back where the e-paper module has its EP_J1 (pin 1 at (9, 16.6), its mouth to the board's +y end), so the same
cable fits all three modules. OL_J1 pin 3 (the e-paper's BUSY) is held high through R2: the keyboard tells the
modules apart by it. Pin 2 (the e-paper's LED) is open.

v1.2 has OL_J1 where v1.1 (in the history) had OL_FPC1, a 10-pin 0.5 mm FFC socket:

- OL_J1's pad k is on OL_FPC1's pad k's net, its two tabs on GND.
- The screen's lines and 3.3V are cut where they come down from the panel and routed again to OL_J1's pads.
- 0.96inch: C6 and R2 are out of the housing's and the plug's way.
- 2.23inch: the boost (U1, L1, C6, C7, R3) is 6.2 mm to +x and 31 mm to -y, past the slot's -y end, with its
  copper; R1 and R2 moved, its lines routed again; a GND via and a short B.Cu track join OL_J1's pad 10 to the pour.
  Some of the new F.Cu lines run under the panel's glass.

A script made v1.2 from v1.1 and is not kept here: edit the boards and the schematics from now on.

The cable is the e-paper module's: PAP-10V-S housings, SPHD-001T-P0.5 contacts, 22 AWG, flat and without a twist, so
the keyboard's pin k meets OL_J1 pin 11 - k (from the keyboard's pin 1: GND, 3V3, DIN, CLK, CS, DC, RST, BUSY, LED,
GND), into ErgoCai's B10B-PASK (screen/screen-socket-pa). OL_J1 is 5.7 mm tall, 6.2 with its plug in: the standoffs
are 8 mm.

The .glb files here are Linux exports (KiCad 9.0.2, OpenCascade 7.6: fewer colours); on main the glb workflow
(tools/export_glb.py) writes them again with the macOS app's.
