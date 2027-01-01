# e-paper/2.13inch

A GDEY0213B74 panel (2.13 inch, SSD1680) and a WS2812B-Mini status LED, on four M2 standoffs over the keyboard's
18650. The keyboard's cable plugs into EP_J1, a JST SM10B-PASS-TBT (LCSC C495729: surface mount, side entry, no
bosses), on the back at the LED's end, centred, its mouth to that end, so the same board fits the left and the right
half.

v1.3 changes two things on v1.2's back:

- R3 (the LED's 330 Ω data resistor) and C11 (its 0.1 µF) are gone. They were the only parts between EP_J1's mouth
  (y 25.75) and the board's end (y 34.4), where the PAP-10V-S plug (22 mm wide, 8 long, 5.8 thick: about 0.4 mm over
  the board on its way in) and the fingers that push it go. GPIO_DIN runs straight to EP_RGB1's DIN. The
  WS2812B-Mini-V6 needs neither: its datasheet (V1.1) asks for no outside parts, capacitors included (p. 1), and its
  application circuit drives DI from the controller directly (p. 4). It is on the keyboard's 3.3V, the MCU's, with C1
  (1 µF) and C8 (4.7 µF) on that rail here.
- EP_HDR1, v1.1's DNP test pins (1×9, 2.54 mm; pins 1 to 9: 3.3V, GND, EP_DIN, EP_CLK, EP_CS, EP_DC, EP_RST, EP_BUSY,
  GPIO_DIN), is back at x 11.5, 6 mm nearer the FPC end than in v1.1: pin 1 at y -8.32, pin 9 at y 12.0, its courtyard
  0.23 mm short of EP_J1's. Pins 1 to 8 each have a B.Cu stub to a via on their F.Cu line; pin 9 has an F.Cu line to a
  via on GPIO_DIN under EP_J1's housing. Its tails come out under the panel: fit it before the panel is taped on, and
  cut them flush. Fitted, it stands about 8.5 mm off the back, more than the standoffs, so it stays out of a keyboard's
  module; its 3D model is hidden, and the .glb shows only its holes.

The back's two version lines moved to x 1.3, clear of EP_HDR1 and of every via.

v1.2 had EP_J1 where v1.1 (in the history) had EP_FPC2, a 10-pin 0.5 mm FFC socket:

- EP_J1's pad k is on EP_FPC2's pad k's net, its two tabs on GND.
- EP_HDR1 went (its pin 9 and its body were where EP_J1's tab and housing go), and R3 moved 2.2 mm nearer the board's
  end, which left it under the plug. v1.3 has EP_HDR1 again and no R3.
- The F.Cu lines from EP_FPC1 end in vias 0.8 mm apart (y 13.9 to 9.1), each with a B.Cu L to its pad; GPIO_DIN goes
  from pin 2 under the housing to R3. The two GND vias in the new copper's way are gone.

Scripts made v1.2 from v1.1 and v1.3 from v1.2, and are not kept here: edit the board and the schematic from now on.

The cable: PAP-10V-S housings, SPHD-001T-P0.5 contacts, 22 AWG, flat and without a twist, so the keyboard's pin k
meets EP_J1 pin 11 - k (from the keyboard's pin 1: GND, 3V3, DIN, CLK, CS, DC, RST, BUSY, LED, GND). On the keyboard
it is ErgoCai's B10B-PASK (screen/screen-socket-pa: top entry, on the front) or ErgoCai Curved's carrier's S10B-PASK-2
(screen/screen-socket-pa-side: side entry, the same pins).

EP_J1 is 5.7 mm tall, 6.2 with its plug in: the standoffs are 8 mm on ErgoCai. ErgoCai Curved has none: the module is
inside the case, under the e-ink's plate, its front against the plate's underside, held by four M2 x 4 self-tapping
screws up through its holes; the panel shows through the plate's window and the LED through a 3 mm hole, the glass and
the LED in pockets in the underside. Past the glass's ends (|y| > 29.9) the front lies flat on the plate, but for the
LED's pocket (|x| < 2.7) at the LED's end and the FPC's (|x| < 8.13) at the other: nothing else may stand on the front
there. Plug the cable into EP_J1 before the module goes in.

The .glb here is a Linux export (KiCad 9.0.2, OpenCascade 7.6: fewer colours); on main the glb workflow
(tools/export_glb.py) writes it again with the macOS app's.
