# PMW3610-pogo: order files (JLCPCB)

What JLCPCB makes and assembles the trackball module board from, written by `tools/jlc_fab.py` from
`../PMW3610-pogo.kicad_pcb`.

| file | what |
|---|---|
| `PMW3610-pogo-gerbers.zip` | the Gerbers (2 copper layers, both masks, silkscreens and pastes, Edge.Cuts) and the drill files: upload it on the PCB order page |
| `PMW3610-pogo-bom.csv`, `-cpl.csv` | the BOM (7 rows) and the CPL (11 parts, all on the bottom), in JLCPCB's columns: upload them for assembly |
| `PMW3610-pogo-drc.rpt`, `.json` | KiCad's DRC of the board with its rules (`../PMW3610-pogo.kicad_dru`: JLCPCB's plated-hole rules and pad to silkscreen 0.15 mm), all severities: no rule violations, 0 unconnected, schematic parity 0 |
| `PMW3610-pogo-jlc-geo.txt`, `.json` | its smallest features against JLCPCB's capabilities (`tools/jlc_geo.py`): nothing under the minimum; TB_U1's rings, at the minimum but under the recommended value, below |
| `PMW3610-pogo-fab.json` | the run's report: layers, files, BOM and CPL rows, the parts left out and why, the placement corrections, the zones |

The DRC's only warnings, `lib_footprint_issues`, say that KiCad in the container has no footprint libraries
configured; they are not about the board.

## What to choose

PCB:
- FR-4, 2 layers, 29 × 26 mm, 1.6 mm thick: the sensor's lens is made for 1.6 (its reference plane 4.35 mm over the
  board's lens side).
- Vias 0.305/0.61 mm (20): the default via option. Via covering: tented. Outer copper 1 oz.
- Surface finish and mask colour as economic assembly offers them at 2 layers and 1.6 mm (JLCPCB's order page,
  2026-12-30): HASL, with lead or lead-free, in green, black, blue or purple; HASL with lead in red or white. No two
  pads of different nets have mask openings nearer than 0.3 mm, which does for any colour.

Assembly:
- Economic, bottom side: all 11 parts are on the bottom.
- Soldered by hand, not in the BOM: TB_U1 (PMW3610DM-SUDU) and the pogo pins TB_P1-TB_P6, all through-hole. Not parts:
  the cup TB_CUP1 and the M2 holes H1-H4.
- The CPL turns TB_U2 (SOT-23-5, C3748843) by 270° to JLCPCB's own footprint for it, and gives a bottom part's
  rotation as seen from below. Look at TB_U2 in the placement preview.

At the minimum, under what JLCPCB recommends (`-jlc-geo.txt`): TB_U1's 16 plated rings are 0.20 mm (a 0.70 hole in a
1.10 pad), where 2 layers need 0.18 and JLCPCB recommends 0.25. A 1.20 pad breaks the board's own rules: 0.45 mm
from the lens aperture's edge at every pin (the board asks 0.5), and 0.155 mm from a GND via at pin 12 (the Pump
netclass asks 0.2). A smaller hole would have to be checked against the sensor's leads first (not done).

## Writing them again

From the repository's root, after any change to the board:

    docker run --rm --platform linux/amd64 --user "$(id -u):$(id -g)" -e HOME=/tmp -v "$PWD":/w -w /w kicad/kicad:9.0.2 \
      python3 tools/jlc_fab.py trackball/PMW3610-pogo/PMW3610-pogo.kicad_pcb trackball/PMW3610-pogo/jlc --drc --geo

The Gerbers' and the DRC report's dates change with every run, and so can the place `-jlc-geo` names for a smallest
copper spacing or hole to copper (KiCad's DRC names one neighbour per track); with the board as it is, nothing else
does.
