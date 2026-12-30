# The card's order files (JLCPCB)

What JLCPCB makes and assembles the nRF52840 card from, written by `tools/jlc_fab.py` from
`../ErgoCai_nRF52840_Card_2x25.kicad_pcb`.

| file | what |
|---|---|
| `ErgoCai_nRF52840_Card_2x25-gerbers.zip` | the Gerbers (4 copper layers, both masks, silkscreens and pastes, Edge.Cuts) and the drill files: upload it on the PCB order page |
| `ErgoCai_nRF52840_Card_2x25-bom.csv`, `-cpl.csv` | the BOM (29 rows) and the CPL (44 parts, all on the top), in JLCPCB's columns: upload them for assembly |
| `ErgoCai_nRF52840_Card_2x25-drc.rpt`, `.json` | KiCad's DRC of the board with the card's rules (`../ErgoCai_nRF52840_Card_2x25.kicad_dru`), all severities: 0 violations, 0 unconnected |
| `ErgoCai_nRF52840_Card_2x25-jlc-geo.txt`, `.json` | its smallest features against JLCPCB's capabilities (`tools/jlc_geo.py`): nothing under the minimum; what is at the minimum but under the recommended value is below |
| `ErgoCai_nRF52840_Card_2x25-fab.json` | the run's report: layers, files, BOM and CPL rows, the parts left out and why, the placement corrections, the zones |

## What to choose

PCB:
- FR-4, 4 layers, 17 × 50 mm, 1.0 mm thick.
- Impedance control: no; layer stack-up JLC04101H-7628, JLCPCB's default at 1.0 mm (one 7628 prepreg, 0.2104 mm,
  from F.Cu to In1: the RF line's 0.33 mm is 50 ohm on it).
- Min via hole size / diameter: 0.15mm/(0.25/0.3mm), at extra cost: the card has 147 vias of 0.15/0.35 and 35 of
  0.20/0.45.
- Via covering: tented (the masks cover every via). Surface finish: HASL with lead. Outer copper 1 oz.
- Any mask colour: the narrowest mask dam between pads is 0.175 mm (JLCPCB keeps 0.10 on green, 0.13 on the others).
- 10 cards: both halves of the three keyboards, and 4 spare.

Assembly:
- Economic, top side.
- 44 parts, 29 kinds: 15 from JLCPCB's basic library, 2 preferred extended (no feeder fee in economic assembly), 12
  extended. C41 and C42 are not fitted (DNP); J3, the 2×25 header, is not in the BOM: it is soldered by hand.
- The CPL already turns U1 (nRF52840, C190794) by 270°, D2 (C552596) by 180° and moves J1 (C165948) 1.394 mm towards
  its signal pads from this footprint's origin, as JLCPCB's own footprints for them want (the fields
  `FT Rotation Offset` and `FT Position Offset`, from `../build/lcsc.json`). Look at U1, D2 and J1 in the placement
  preview. Fabrication Toolkit reads the same fields; with it, turn its own corrections (its table by footprint name,
  `transformations.csv`) off for this board, or it turns U2's QFN by another 90°.

At the minimum, under what JLCPCB recommends (`-jlc-geo.txt`): 10 places where a plated hole is 0.310 to 0.346 mm
from a track, where 0.28 is the minimum and 0.35 recommended: J3's pads 1, 2 and 49 (twice) at 0.310, 44 at 0.332 and
42 at 0.346, and J1's shield slot S1 at 0.330 (IO14) and 0.340 (IO22), two track pieces each. Only the router can move
those tracks; the holes are the header's and the USB-C shell's.

## Writing them again

From the repository's root, after any change to the board:

    docker run --rm --platform linux/amd64 --user "$(id -u):$(id -g)" -e HOME=/tmp -v "$PWD":/w -w /w kicad/kicad:9.0.2 \
      python3 tools/jlc_fab.py mcu/ErgoCai_card_2x25/card/ErgoCai_nRF52840_Card_2x25.kicad_pcb mcu/ErgoCai_card_2x25/card/jlc --drc --geo

The Gerbers' and the DRC report's dates change with every run, and so can the place `-jlc-geo` names for a smallest
copper spacing or hole to copper (KiCad's DRC names one neighbour per track); with the board as it is, nothing else
does.
