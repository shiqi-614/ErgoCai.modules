# boards/ErgoCai_Curved

ErgoCai Curved's four 2-layer boards, routed, with the files JLCPCB makes and assembles them from, and a panel of 16
key boards for JLCPCB's economic assembly. The keyboard is ergogen-gui's `ErgoCaiCurved` example: ergogen and
KicadGen made its two halves from it, with this repository's modules and ErgoCaiLib's footprints, and each half was
cut into its boards.

| folder | board | how many | size (mm, edge centre line) | vias | assembly |
|---|---|---|---|---|---|
| `key/` | a key's board: its switch, diode and two IDC contacts | 70 (34 right, 36 left) | 17.7 × 17.0 | 2 | JLCPCB, bottom side: D1, SW1 |
| `key_panel/` | 16 key boards, 4 × 4, joined by mouse bites | 5 panels (80 boards) | 76.8 × 74.0 | 32 | JLCPCB, economic, bottom side: D1_A-D1_P, SW1_A-SW1_P |
| `carrier_right/` | the right half's carrier: the card's 2×20 header, the PA sockets to the matrix, screen and stick, SWD; past its outer end, on a 4.42 × 10 bridge, its battery end: the cell's JST PH socket and the power switch | 1 | 132.2 × 40.17 | 68 | by hand |
| `carrier_left/` | the left half's carrier, the same battery end | 1 | 132.2 × 40.17 | 81 | by hand |
| `pogo_seat/` | the stick's seat: its PA socket and the pogo pins' pads | 1 | 30.2 × 27.2 | 0 | by hand |

The key board's edge is a 17 × 17 square with a 3.5 mm stretch on its left 0.7 mm further out, round the hot-swap
socket's pin-1 pad. The 70 key boards cut out of the two halves are one design. Order the key boards either as
`key/` (single boards) or as `key_panel/` (panels), not both.

## In each folder

- `<board>.kicad_pcb`, `<board>.kicad_pro`: the board and its project (KicadGen's template: hole to copper 0.2,
  hole to hole 0.45, legend text 1.0 high with a 0.17 stroke, 1:6 as JLCPCB prefers; 0.15 the minimum stroke).
- `<board>.kicad_dru`: the custom rules KiCad's DRC reads with the project: JLCPCB's plated-hole limits (PTH to track
  0.28, via hole and NPTH hole to a PTH pad's copper 0.2, ring 0.18 for 2 layers, pad hole to hole 0.45) and its
  legend's 0.15 from pads. `key_panel.kicad_dru` has one rule more, for the mouse bites (below).
- `fp-lib-table`: ErgoCaiLib's footprints by `${ERGOCAI_LIB}`, as the 3D models are. Set `ERGOCAI_LIB` to an
  ErgoCaiLib checkout (KiCad: Preferences, Configure Paths) before opening the board; the DRC then also checks each
  footprint against the library.
- `jlc/`, as this repository's other `jlc/` folders have them:
  - `<board>-gerbers.zip`: the Gerbers and the drill files (RS-274X, Protel extensions, X2; plated and non-plated
    holes in separate Excellon files, mm) and the job file, as JLCPCB's KiCad 9 guide asks: upload it on the PCB
    order page;
  - `<board>-drc.json`, `<board>-drc.rpt`: KiCad 9.0.2's DRC of the board with its `.kicad_dru`, all severities;
  - `<board>-jlc-geo.txt`, `.json`: `tools/jlc_geo.py`'s report, the board's smallest features against JLCPCB's
    capabilities (2 layers, 1 oz);
  - `<board>-fab.json`: the export's report (layers, files, the BOM's and CPL's rows, the parts left out and why);
  - `<board>-track-angles.json` (not on the panel): the tracks' lengths by angle; all are at multiples of 45 degrees;
  - `<board>.png`: a picture of the copper; the panel's is KiCad's plot of its copper, back legend and outline, with
    the holes, seen from the front;
  - `key/jlc/` and `key_panel/jlc/` also: `-bom.csv` and `-cpl.csv` (JLCPCB's BOM and CPL), and `-cpl-check.txt`.

DRC, every board and the panel: 0 violations at any severity, 0 unconnected.

`tools/jlc_geo.py`: nothing under JLCPCB's minimum on the four boards. Under what JLCPCB recommends: the rings
(below) and, on the key board, the 0.215 from the switch's 1.75 mm peg hole to the socket's pin-1 pad (JLCPCB's
NPTH to track is 0.2; the report reads it against PTH to track's 0.35). On the panel it also lists the 288 pairs of
neighbouring mouse bites, 0.3 mm apart, as under JLCPCB's 0.45 between pad holes: it counts every hole a footprint
has as a pad's. JLCPCB asks 0.2-0.3 mm between mouse bites (below), and the panel's DRC holds them to that.

## Ordering

2 layers, 1.6 mm, 1 oz. The pogo seat ENIG: `JOYSTICK_P1`'s pads are the pogo pins' gold contacts (its
footprint's description). The key panel, with economic assembly: surface finish and mask colour as economic assembly
offers them at 2 layers and 1.6 mm (JLCPCB's order page, 2026-12-30): HASL, with lead or lead-free, in green, black,
blue or purple; HASL with lead in red or white. The others any finish. The rings: 0.25 on the carriers' 2×20
header (2.00 mm pitch), 0.225 on the PA and PH sockets, 0.25 on the switch pins; JLCPCB's 2-layer minimum is 0.18,
0.25 recommended.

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

### The key panel

`key_panel/key_panel.kicad_pcb` is `key/key.kicad_pcb` 16 times, for JLCPCB's economic assembly, which takes a
panel joined by mouse bites and not one with V-cuts (JLCPCB's PCB Panelization page: V-cut is not supported in
economic assembly; its PCBA FAQ: panelize for economic assembly with mouse bites, and JLCPCB adds the fiducials).

- 4 × 4 boards, 2 mm apart (from a board's right edge to the next one's outset; 2.7 mm to the rest of its left
  edge), with nothing round them: 76.8 × 74.0 mm, 77.2 × 74.4 over the 0.4 mm edge lines. JLCPCB's capability page suggests 5 mm rails with 2 mm tooling holes and 1 mm
  fiducials for its SMT assembly; with them the panel would be 76.8 × 84 mm.
- The boards are joined along their top and bottom edges only, where their copper is 1.09 mm and more from the
  edge: two tabs between a board and the one under it, at x 91.5-97.1 and 103.1-108.5 in the key board's frame
  (5.6 and 5.4 mm wide; JLCPCB's tab with mouse bites is 5 mm at least). In the gap between two rows a bridge joins
  a board's right tab to the next column's left tab, which holds the columns together. The left and right edges are
  milled all along: the socket's pads come to 0.55 mm of the right edge and into the left one's outset.
- Each tab has a row of 0.5 mm non-plated holes on each of its two boards, 0.25 mm inside the board's edge, 0.8 mm
  apart (0.3 mm between them), 7 to a row, 336 in all: JLCPCB's mouse bites are 0.5-0.8 mm and 0.2-0.3 mm apart.
  The holes are the footprints `MB1`-`MB336`, in neither the BOM nor the CPL, and `key_panel.kicad_dru`'s last rule
  holds two of them 0.2 mm apart where the board's 0.45 holds every other pair of holes. A broken edge stays
  serrated, as JLCPCB says; the holes are inside the board's outline, and so are the serrations.
- Board n (1 to 16 along the rows from the top left) has its nets as `Board_<n>-<net>`, so the DRC checks each
  board on its own, and its references with a letter, `D1_A` and `SW1_A` on board 1 to `D1_P` and `SW1_P` on 16: the
  BOM has 2 rows with 16 designators each, the CPL 32 parts. `key_panel-cpl-check.txt` places JLCPCB's own
  footprints on all 16 boards: the same numbers as on one.
- On JLCPCB's order page: delivery format "Panel by Customer", different design 1, panel format 4 columns by 4
  rows, 5 panels for 80 boards (70 needed). Assembly: economic, bottom side, `key_panel-bom.csv` and `key_panel-cpl.csv`.

By hand (not in a BOM):

| board | parts |
|---|---|
| carrier_right | the card's 2×20 2.00 mm header (MCU_U1, C27985179); JST PA side-entry sockets S07B-PASK-2 (columns), S06B-PASK-2 (rows), S10B-PASK-2 (screen), S06B-PASK-2 (stick); SWD, 6 holes 2.54; on the battery end JST PH side-entry S2B-PH-K (the cell) and the slide switch SK12D07VG5 (C431548) |
| carrier_left | the 2×20 header; S07B, S06B, S10B; SWD; S2B-PH-K, SK12D07VG5 |
| pogo_seat | S06B-PASK-2; `JOYSTICK_P1` is six bare pads for the stick's pogo pins |
| key (× 70) | two IDC contacts C597805 |

## How they were made

The halves from ergogen-gui's `ErgoCaiCurved` by ergogen and KicadGen; each half cut into its boards along its
Edge.Cuts; the key boards compared in their switch's frame and one kept; the pogo seat turned square. Each board
was then routed by an A* router on a 0.1 mm grid, two layers, at multiples of 45 degrees, from a plan per board, and
the key board copied 16 times into the panel. The router, the panel's script and the flow's other scripts are not in
this repository.

The order files were written by a copy of `tools/jlc_fab.py` with `--drc` and the board's `.kicad_dru`, and the
geometry reports by `tools/jlc_geo.py` as it is. The copy reads two things that this repository's `jlc_fab.py` does
not yet: a footprint's `FT Layer Override` (without it the socket's CPL row says top), and the board's
`fp-lib-table`, which it gives the DRC for its library checks.

The boards here were generated again after the legends' strokes went to 0.17: the same tracks, vias, footprints
and edges as before, and the Gerbers the same but for the legend, so the files keep their earlier identifiers and
only the strokes changed in them.

The carriers were then made again when each half's battery board became part of its carrier, as its battery end:
the cell's socket, the switch and the five M2 holes where they were, and no PA sockets and no lead between the two.
Generated, cut and routed anew, from the router's plan for each half, their tracks and files are new; the battery,
switch and ground nets in 0.4 mm tracks. The other boards are as they were.

The carriers were made again when the card went to its 2×20 2.00 mm header: the halves generated with
`mcu/ErgoCai_card_2x20` (the header's pads 1.35 mm with 0.85 holes), the M2 hole beside the header and the row of PA
sockets in front of it moved for the header's larger room, cut, and both carriers routed anew from a plan per half;
their tracks and files are new. The stick's two analog lines are on the header's two AIN pins that are not
low-frequency ones (P0.04, P0.05): a trackball on the pogo seat takes its SPI from the same two pogo pins. The left
half's header pads are 0.019 mm off the router's 0.1 mm grid (the header at x -142.119): its plan moves the grid
0.08 mm along x, so that the grid's cells are on the pads' centres and a 0.25 mm track passes between two pads. The
other boards, cut from the new halves, are the ones cut from the old: the same footprints, pads, nets and edges.
