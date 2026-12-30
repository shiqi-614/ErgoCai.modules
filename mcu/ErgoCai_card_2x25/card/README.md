# mcu/ErgoCai_card_2x25/card

The nRF52840 card itself: 4 layers, 1.0 mm, 17 × 50 mm, its 2×25 header (J3, 1.27 mm) into the keyboard board.
One level up, `ErgoCai_card_2x25.kicad_pcb` and `.pins.yaml` are the card as the keyboard boards see it (MCU_CARD1,
its header's holes and nets); this folder is what JLCPCB makes and assembles.

- `ErgoCai_nRF52840_Card_2x25.kicad_pcb`, `.kicad_pro`: the card, the project with its minimums and net classes.
  `.kicad_dru`: its custom rules (the RF lines' gap to the GND pour, JLCPCB's plated-hole rules), which KiCad's DRC
  reads with the project.
- `models/`: the parts' 3D models, by `${KIPRJMOD}/models/`.
- `build/`: the card from its spec, end to end (`build/build.sh`, its header says what each step does).
  `card.env` holds the flow's parameters, `lcsc.json` each part's LCSC number and JLCPCB library (basic, preferred
  or extended), with the values from Nordic's reference circuit (nRF52840 Product Specification, configuration 7).

## Build

    mcu/ErgoCai_card_2x25/card/build/build.sh [run directory]

Needs Docker (`kicad/kicad:9.0.2`, linux/amd64), python3 and a C compiler that builds for the container (cc on
Linux x86-64). About 40 s. The same inputs give the same board byte for byte; keep the scripts', the intermediate
files' and `lib/card18.pretty`'s names as they are (`build.sh` says why). The last step writes `lcsc.json` into the
board as fields (`tools/part_fields.py`), runs the DRC and prints its summary: 0 violations, 0 unconnected.

## Order files

    docker run --rm --platform linux/amd64 --user "$(id -u):$(id -g)" -e HOME=/tmp -v "$PWD":/w:ro -v /tmp/fab:/o \
      kicad/kicad:9.0.2 python3 /w/tools/jlc_fab.py /w/mcu/ErgoCai_card_2x25/card/ErgoCai_nRF52840_Card_2x25.kicad_pcb /o --drc

from the repository's root writes the Gerbers and drill files (one zip), the BOM and the CPL (`tools/jlc_fab.py`
says how). 44 parts, all on the top; C41 and C42 are not fitted, J3 is not in the BOM.

- The CPL places U1 (nRF52840, LCSC C190794) turned 270°, D2 (C552596) 180° and J1 (C165948) 1.394 mm towards its
  signal pads from this footprint's origin: JLCPCB's own footprints for them differ by that much
  (`FT Rotation Offset`, `FT Position Offset` in `lcsc.json`). Fabrication Toolkit reads the same fields; turn its
  automatic corrections (its table by footprint name, `transformations.csv`) off for this board: they would turn
  U2's QFN by another 90°.
- The vias are 0.15/0.35 mm (147) and 0.20/0.45 mm (35): order with JLCPCB's 0.15 mm via option.
- Order 4 layers, 1.0 mm, stack-up JLC04101H-7628 (JLCPCB's default for 1.0 mm: one 7628 prepreg, 0.2104 mm, from
  F.Cu to In1, on which the RF line's 0.33 mm is 50 ohm), no impedance control, leaded HASL; economic assembly, top
  side. 10 cards: both halves of the three keyboards, and 4 spare.
