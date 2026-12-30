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
- Via covering: tented (the masks cover every via). Outer copper 1 oz.
- Surface finish: HASL with lead. At 4 layers and 1.0 mm, economic assembly offers HASL only (with or without lead),
  and green only (JLCPCB's order page and PCBA capabilities, 2026-12-30). U1's 73 round pads (the nRF52840's aQFN73)
  are 0.275 mm, Nordic's land pad (nAN40: copper 0.275, paste 0.30, mask 0.375, for a 0.1 mm stencil), so they are
  not among the BGA pads of 0.20-0.25 mm for which JLCPCB's capability page asks for ENIG. The same note's land
  pattern page recommends ENIG or a similar finish, "as the copper pad diameter is small, to ensure an even surface
  with good solderability": HASL's coat is not flat on pads this small, so the paste and the joints under U1 can come
  out uneven, an open ball or a bridge that only an X-ray shows (JLCPCB X-rays BGA and QFN parts by itself). ENIG
  means standard assembly at 1.0 mm, or a 1.6 mm card (economic assembly has ENIG at 4 layers only at 1.6), which this
  card is not made for. The files are the same either way.
- Mask: U1's openings are 0.315 mm, 0.02 over the copper on each side, not Nordic's 0.375. JLCPCB keeps at least
  0.09 mm from a mask opening to a track (its LDI mask can open 1:1 to the pad); at 0.375, five of U1's pads (AD2,
  AD16, AC24, AD10 and W1) would come to 0.063-0.068 mm from a track or via of another net, at 0.315 the nearest is
  0.093 (`-jlc-geo.txt`, "mask opening to copper of another net"). Colour: green, for economic assembly. The
  narrowest mask dam between pads, 0.175 mm, would do for any colour (JLCPCB keeps a dam of 0.10 mm on green, red,
  yellow, blue and purple, 0.13 on black and white).
- 10 cards: both halves of the three keyboards, and 4 spare.

Assembly:
- Economic, top side. U1's balls are 0.5 mm apart, centre to centre: the smallest BGA pitch economic assembly takes
  (PCBA capabilities, 2026-12-30).
- 44 parts, 29 kinds: 15 from JLCPCB's basic library, 2 preferred extended (no feeder fee in economic assembly), 12
  extended. C41 and C42 are not fitted (DNP); J3, the 2×25 header, is not in the BOM: it is soldered by hand.
- The CPL already turns U1 (nRF52840, C190794) by 270°, D2 (C552596) by 180° and moves J1 (C165948) 1.394 mm towards
  its signal pads from this footprint's origin, as JLCPCB's own footprints for them want (the fields
  `FT Rotation Offset` and `FT Position Offset`, from `../build/lcsc.json`). Look at U1, D2 and J1 in the placement
  preview. Fabrication Toolkit reads the same fields; with it, turn its own corrections (its table by footprint name,
  `transformations.csv`) off for this board, or it turns U2's QFN by another 90°.
- Stencil: Nordic's land pad is for a 0.1 mm stencil, and the paste layer has its 0.30 mm openings on U1. How thick
  an economic assembly's stencil is, JLCPCB's pages do not say (its PCBA capabilities and the order page's help,
  2026-12-30). Its stencil page says that its engineers choose the thickness from 0.10, 0.12, 0.15, 0.18 and 0.20 mm
  by the design, commonly 0.10-0.12 for fine-pitch BGA and QFN parts, and that they change the openings of ICs, BGAs
  and parts of 0805 or larger by their own standard unless a remark asks for the paste layer 1:1.

At the minimum, under what JLCPCB recommends (`-jlc-geo.txt`):
- 10 places where a plated hole is 0.310 to 0.346 mm from a track, where 0.28 is the minimum and 0.35 recommended:
  J3's pads 1, 2 and 49 (twice) at 0.310, 44 at 0.332 and 42 at 0.346, and J1's shield slot S1 at 0.330 (IO14) and
  0.340 (IO22), two track pieces each. Only the router can move those tracks; the holes are the header's and the
  USB-C shell's.
- The 147 vias' 0.15 mm holes, where JLCPCB prefers 0.20 or more: the via option above.

## Writing them again

From the repository's root, after any change to the board:

    docker run --rm --platform linux/amd64 --user "$(id -u):$(id -g)" -e HOME=/tmp -v "$PWD":/w -w /w kicad/kicad:9.0.2 \
      python3 tools/jlc_fab.py mcu/ErgoCai_card_2x25/card/ErgoCai_nRF52840_Card_2x25.kicad_pcb mcu/ErgoCai_card_2x25/card/jlc --drc --geo

The Gerbers' and the DRC report's dates change with every run, and so can the smallest copper spacing or hole to
copper that `-jlc-geo` lists, and where (KiCad's DRC names one neighbour per track, whichever its threads meet first);
with the board as it is, nothing else does.
