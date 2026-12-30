# Alpsalpine-pogo: order files (JLCPCB)

What JLCPCB makes the joystick module board from, written by `tools/jlc_fab.py` from `../Alpsalpine-pogo.kicad_pcb`.
It has no part for JLCPCB to assemble, so no BOM or CPL.

| file | what |
|---|---|
| `Alpsalpine-pogo-gerbers.zip` | the Gerbers (2 copper layers, both masks, silkscreens and pastes, Edge.Cuts) and the drill files: upload it on the PCB order page |
| `Alpsalpine-pogo-drc.rpt`, `.json` | KiCad's DRC of the board with its rules (`../Alpsalpine-pogo.kicad_dru`: JLCPCB's plated-hole rules and pad to silkscreen 0.15 mm), all severities: no rule violations, 0 unconnected, schematic parity 0 |
| `Alpsalpine-pogo-jlc-geo.txt`, `.json` | its smallest features against JLCPCB's capabilities (`tools/jlc_geo.py`): nothing under the minimum or under the recommended value |
| `Alpsalpine-pogo-fab.json` | the run's report: layers, files, BOM and CPL rows, the parts left out and why, the placement corrections, the zones |

The DRC's only warnings, `lib_footprint_issues`, say that KiCad in the container has no footprint libraries
configured; they are not about the board.

## What to choose

- FR-4, 2 layers, 29 × 26 mm, 1.6 mm thick. No vias. Surface finish: HASL, with lead or lead-free.
  Outer copper 1 oz. Any mask colour.
- No assembly: the joystick JT_J1 (Alps RKJXV122400R) and the pogo pins JT_P1-JT_P6 are through-hole, soldered by
  hand; H1-H4 are M2 holes.

## Writing them again

From the repository's root, after any change to the board:

    docker run --rm --platform linux/amd64 --user "$(id -u):$(id -g)" -e HOME=/tmp -v "$PWD":/w -w /w kicad/kicad:9.0.2 \
      python3 tools/jlc_fab.py joystick/Alpsalpine-pogo/Alpsalpine-pogo.kicad_pcb joystick/Alpsalpine-pogo/jlc --drc --geo

The Gerbers' and the DRC report's dates change with every run, and so can the place `-jlc-geo` names for a smallest
copper spacing or hole to copper (KiCad's DRC names one neighbour per track); with the board as it is, nothing else
does.
