# boards/ErgoCai_Curved

ErgoCai Curved's five 2-layer boards, routed, with the files JLCPCB makes and assembles them from. The keyboard is
ergogen-gui's `ErgoCaiCurved` example: ergogen and KicadGen made its two halves from it, with this repository's
modules and ErgoCaiLib's footprints, and each half was cut into its boards.

| folder | board | how many | size (mm, edge centre line) | vias | assembly |
|---|---|---|---|---|---|
| `key/` | a key's board: its switch, diode and two IDC contacts | 70 (34 right, 36 left) | 17.7 × 17.0 | 2 | JLCPCB, bottom side: D1, SW1 |
| `carrier_right/` | the right half's carrier: the card's 2×25 header, the PA sockets to the matrix, screen, battery and stick, SWD | 1 | 99.18 × 33.07 | 90 | by hand |
| `carrier_left/` | the left half's carrier | 1 | 99.18 × 33.07 | 81 | by hand |
| `battery/` | the cell's board: its JST PH socket, the power switch, a PA socket to each side | 2 (one each half) | 29.6 × 17.1 | 1 | by hand |
| `pogo_seat/` | the stick's seat: its PA socket and the pogo pins' pads | 1 | 30.2 × 27.2 | 0 | by hand |

The key board's edge is a 17 × 17 square with a 3.5 mm stretch on its left 0.7 mm further out, round the hot-swap
socket's pin-1 pad. The 70 key boards cut out of the two halves are one design.

## In each folder

- `<board>.kicad_pcb`, `<board>.kicad_pro`: the board and its project (KicadGen's template: hole to copper 0.2,
  hole to hole 0.45, legend text 1.0 × 0.15).
- `<board>.kicad_dru`: the custom rules KiCad's DRC reads with the project: JLCPCB's plated-hole limits (PTH to track
  0.28, via hole and NPTH hole to a PTH pad's copper 0.2, ring 0.18 for 2 layers, pad hole to hole 0.45) and its
  legend's 0.15 from pads.
- `fp-lib-table`: ErgoCaiLib's footprints by `${ERGOCAI_LIB}`, as the 3D models are. Set `ERGOCAI_LIB` to an
  ErgoCaiLib checkout (KiCad: Preferences, Configure Paths) before opening the board; the DRC then also checks each
  footprint against the library.
- `jlc/`:
  - `gerbers/`: the Gerbers and the drill files (RS-274X, Protel extensions, X2; plated and non-plated holes in
    separate Excellon files, mm), as JLCPCB's KiCad 9 guide asks. Zip the folder's files to upload them (this
    repository ignores `.zip` and `.gbrjob` files, so the zip and the job file are not here);
  - `<board>-drc.json`, `<board>-drc.rpt`: KiCad 9.0.2's DRC of the board with its `.kicad_dru`, all severities;
  - `<board>-jlc-geometry.json`: the board's smallest features measured against JLCPCB's capabilities (2 layers,
    1 oz); nothing below them;
  - `<board>-fab.json`: the export's report (layers, files, the BOM's and CPL's rows, the parts left out and why);
  - `<board>-track-angles.json`: the tracks' lengths by angle; all are at multiples of 45 degrees;
  - `<board>.png`: a picture of the copper;
  - `key/jlc/` also: `key-bom.csv` and `key-cpl.csv` (JLCPCB's BOM and CPL), and `key-cpl-check.txt`.

DRC, every board: 0 violations at any severity, 0 unconnected.

## Ordering

2 layers, 1.6 mm, 1 oz. The pogo seat ENIG: `JOYSTICK_P1`'s pads are the pogo pins' gold contacts (its
footprint's description); the others any finish. The rings: 0.185 on the carriers' 2×25 header (1.27 mm pitch), 0.225 on the
PA and PH sockets, 0.25 on the switch pins; JLCPCB's 2-layer minimum is 0.18, 0.25 recommended.

The key board's assembly, bottom side, economic:

| part | ref | LCSC | library | side, rotation |
|---|---|---|---|---|
| 1N4148W, SOD-123 | D1 | C81598 | basic | bottom, 0 |
| hot-swap socket, HanElectricity CPG151101S11-16 | SW1 | C41430893 | extended | bottom, 180 |

- The socket's pads are on the back of the switch's footprint, which is on the front. The footprint's fields say
  where the socket is, as Fabrication Toolkit reads them: `FT Layer Override` bottom, `FT Position Offset`
  -0.635,-3.81 (the socket's origin between its two pegs), `LCSC Part`. `key-cpl-check.txt` places JLCPCB's own
  footprints for both parts by the CPL: the socket's pegs land on the board's holes (0.000 mm), its pads inside ours
  (at most 0.081 mm past them); the diode 0.085 mm off, pin 1 its cathode.
- The two IDC contacts (AVX 9176-400, C597805) are soldered by hand: JLCPCB has no footprint for them to check a
  placement against. 140 for 70 boards.
- A panel of 4 × 4 key boards: V-cut along the rows (their top and bottom edges are straight), 2 mm milled with
  mouse bites between the columns (the left edge's outset stops a V-cut); 76.8 × 78 mm with two 5 mm rails.
  5 panels, 80 boards.

By hand (not in a BOM):

| board | parts |
|---|---|
| carrier_right | the card's 2×25 1.27 mm header (MCU_U1, C2881807); JST PA side-entry sockets S07B-PASK-2 (columns), S06B-PASK-2 (rows), S10B-PASK-2 (screen), S04B-PASK-2 (battery), S06B-PASK-2 (stick); SWD, 6 holes 2.54 |
| carrier_left | the 2×25 header; S07B, S06B, S10B, S04B; SWD |
| battery (× 2) | JST PH side-entry S2B-PH-K (the cell), the slide switch SK12D07VG5 (C431548), one S04B-PASK-2: the one nearer the half's carrier (`pa_battery_l` on the right half, `pa_battery_r` on the left) |
| pogo_seat | S06B-PASK-2; `JOYSTICK_P1` is six bare pads for the stick's pogo pins |
| key (× 70) | two IDC contacts C597805 |

## How they were made

The halves from ergogen-gui's `ErgoCaiCurved` by ergogen and KicadGen; each half cut into its boards along its
Edge.Cuts; the key boards compared in their switch's frame and one kept; the pogo seat turned square. Each board
was then routed by an A* router on a 0.1 mm grid, two layers, at multiples of 45 degrees, from a plan per board,
and the order files written from the result. The router and the flow's scripts are not in this repository.
