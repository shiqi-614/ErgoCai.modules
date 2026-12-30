# 2.13inch: order files (JLCPCB)

What JLCPCB makes and assembles the e-paper module board from, written by `tools/jlc_fab.py` from
`../2.13inch.kicad_pcb`.

| file | what |
|---|---|
| `2.13inch-gerbers.zip` | the Gerbers (2 copper layers, both masks, silkscreens and pastes, Edge.Cuts) and the drill files: upload it on the PCB order page |
| `2.13inch-bom.csv`, `-cpl.csv` | the BOM (10 rows) and the CPL (20 parts: 19 on the bottom, EP_RGB1 on the top), in JLCPCB's columns: upload them for assembly |
| `2.13inch-drc.rpt`, `.json` | KiCad's DRC of the board with its rules (`../2.13inch.kicad_dru`: JLCPCB's plated-hole rules and pad to silkscreen 0.15 mm), all severities: no rule violations, 0 unconnected, schematic parity 0 |
| `2.13inch-jlc-geo.txt`, `.json` | its smallest features against JLCPCB's capabilities (`tools/jlc_geo.py`): nothing under the minimum or under the recommended value |
| `2.13inch-fab.json` | the run's report: layers, files, BOM and CPL rows, the parts left out and why, the placement corrections, the zones |

The DRC's only warnings, `lib_footprint_issues`, say that KiCad in the container has no footprint libraries
configured; they are not about the board.

## What to choose

PCB:
- FR-4, 2 layers, 30 × 68.8 mm, 1.6 mm thick.
- Vias 0.305/0.61 mm (67): the default via option. Via covering: tented. Outer copper 1 oz.
- Surface finish and mask colour as economic assembly offers them at 2 layers and 1.6 mm (JLCPCB's order page,
  2026-12-30): HASL, with lead or lead-free, in green, black, blue or purple; HASL with lead in red or white. The
  narrowest mask dam between pads, 0.20 mm, does for any colour.

Assembly:
- Economic, bottom side only. EP_RGB1 (WS2812B-Mini-V6, C52941386), the one part on the top, is in the BOM and the
  CPL: leave it unplaced in the BOM step and solder it by hand.
- Not in the BOM: EP_HDR1 (the test header, not fitted), the M2 holes H1-H4 and the test pads TP1-TP4.
- The CPL corrects EP_FPC1 (180°, 0.674 mm), EP_J1 (9, -2.225 mm), Q1 and L1 (180°) to JLCPCB's own footprints for
  them; it gives a bottom part's rotation as seen from below. Look at those four in the placement preview.
- EP_J1, the JST SM10B-PASS-TBT (C495729), has had the lowest stock of these parts: look before ordering.

## Writing them again

From the repository's root, after any change to the board:

    docker run --rm --platform linux/amd64 --user "$(id -u):$(id -g)" -e HOME=/tmp -v "$PWD":/w -w /w kicad/kicad:9.0.2 \
      python3 tools/jlc_fab.py e-paper/2.13inch/2.13inch.kicad_pcb e-paper/2.13inch/jlc --drc --geo

The Gerbers' and the DRC report's dates change with every run, and so can the place `-jlc-geo` names for a smallest
copper spacing or hole to copper (KiCad's DRC names one neighbour per track); with the board as it is, nothing else
does.
