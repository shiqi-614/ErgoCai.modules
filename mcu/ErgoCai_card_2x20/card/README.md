# mcu/ErgoCai_card_2x20/card

The nRF52840 card itself: 4 layers, 1.0 mm, 17 × 50 mm, its 2×20 header (J3, 2.00 mm, Hong Cheng
HC-PZ200-8.7L-2x20PZ, C27985179) into the keyboard board.
One level up, `ErgoCai_card_2x20.kicad_pcb` and `.pins.yaml` are the card as the keyboard boards see it (MCU_CARD1,
its header's holes and nets); this folder is what JLCPCB makes and assembles.

- `ErgoCai_nRF52840_Card_2x20.kicad_pcb`, `.kicad_pro`: the card, the project with its minimums and net classes.
  `.kicad_dru`: its custom rules (the RF lines' gap to the GND pour, JLCPCB's plated-hole rules and its 0.15 mm from
  a pad to the silkscreen), which KiCad's DRC reads with the project.
- `models/`: the parts' 3D models, by `${KIPRJMOD}/models/`.
- `build/`: the card from its spec, end to end (`build/build.sh`, its header says what each step does).
  `card.env` holds the flow's parameters, `lcsc.json` each part's LCSC number and JLCPCB library (basic, preferred
  or extended), with the values from Nordic's reference circuit (nRF52840 Product Specification, configuration 7).

## Build

    mcu/ErgoCai_card_2x20/card/build/build.sh [run directory]

Needs Docker (`kicad/kicad:9.0.2`, linux/amd64), python3 and a C compiler that builds for the container (cc on
Linux x86-64). About 1.5 min. The same inputs give the same board byte for byte; keep the scripts', the intermediate
files' and `lib/card18.pretty`'s names as they are (`build.sh` says why). The last steps bring the silkscreen to JLCPCB's
minimums (`tools/silk_min.py`), write `lcsc.json` into the board as fields (`tools/part_fields.py`), run the DRC and
print its summary: 0 violations, 0 unconnected.

## Order files

`jlc/` holds what JLCPCB makes and assembles the card from: the Gerbers and drill files in one zip, the BOM, the CPL,
the DRC report and the board's smallest features against JLCPCB's capabilities. `jlc/README.md` says what to choose on
the order page and how to write them again (`tools/jlc_fab.py`) after a change to the board.
