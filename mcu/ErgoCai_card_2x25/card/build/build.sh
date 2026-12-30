#!/bin/bash
# build.sh [run directory]: the card, ../ErgoCai_nRF52840_Card_2x25.kicad_pcb, end to end from its spec:
#  1. spec_p8.py: card15.json + the chip's balls (aqfn73_pins.json) + card.env -> card17.json, every part, pre-route,
#     zone and rule area as data; make_p4.py: the board from it, with lib/ (card18.pretty, esd.pretty)
#  2. route22.py (astar.c, the A*): the signals, warm-started from warm_src.json (the card before the antenna moved,
#     its signal routes) less the nets in WDROP and whatever now touches another net's copper (warmfilter2.py)
#  3. post16.py's GND stubs and vias for every GND pad, fixstubs.py keeps them and drops the signals
#  4. route22.py again: the signals and the GND stubs that had no room
#  5. post_a17.py twice (trims, silk), post16.py: GND stitching and the zones' fill
#  6. tools/silk_min.py: the silkscreen up to JLCPCB's minimums (lines 0.15, text 1.0, 0.15 from pads: the
#     footprints' 0.12 lines 0.15, a line too near a pad cut back); tools/part_fields.py: each part's LCSC number
#     from lcsc.json (fields only, the copper as it is), the 3D models' paths made project-relative; DRC with the
#     card's rules (--severity-all)
# The intermediate files go into the run directory (default $TMPDIR/ergocai-card). Docker (kicad/kicad:9.0.2,
# linux/amd64), python3 and a C compiler that builds for it (cc on Linux x86-64) are needed.
# The same inputs give the same card byte for byte: kseed.py seeds KiCad's UUIDs from each script's name and its first
# argument's (KiCad 9 saves the footprints in UUID order and the router walks them in file order), so the scripts'
# and the intermediate files' names must stay as they are, and so must the footprints in lib/card18.pretty (KiCad
# loads them all, the unused ones too, and each takes UUIDs).
set -e
B=$(cd "$(dirname "$0")" && pwd)
C=$(dirname "$B")
T=$(cd "$C/../../../tools" && pwd)
R=${1:-${TMPDIR:-/tmp}/ergocai-card}
mkdir -p "$R"
R=$(cd "$R" && pwd)
export R
set -a
. "$B/card.env"
set +a
K="$B/kdocker.sh"
q() { grep -v "Fontconfig\|Debug\|swig" || true; }
cd "$B"
# the router's A*, for the container (no FMA contraction: the same results on every machine)
${CC:-cc} -O2 -ffp-contract=off -shared -fPIC -o "$R/astar.so" astar.c -lm
# J1's place in the plans: hole to hole 0.45 at the USB-C, its body, a keep-out on F.Cu in front of it
J1V=$(python3 -c "
import json; x,y=$JX,$JY
d={'pth_h2h': 0.45, 'j1_body': [round(x-4.88,4), round(y-4.75,4), round(x+4.22,4), round(y+4.75,4)],
   'keep': [{'r': [round(x-3.65,4), round(y-4.55,4), 17.5, round(y+4.55,4)], 'layers': ['F.Cu'], 'block': 1}]}
print(json.dumps(d))")
# 1. spec -> board
python3 -I spec_p8.py card15.json aqfn73_pins.json "$R/card17.json" --layers $LAYERS --rf $RF --rf_feed $RF_FEED --ext $EXT --drop $DROP | q
$K python3 /w/work/make_p4.py /w/run/card17.json /w/lib/card18.pretty /w/run/card17.kicad_pcb /w/run/models 2>&1 \
  | grep -v "Fontconfig\|non-closed\|swig" | tail -2
cp rules18.kicad_pro "$R/card17.kicad_pro"; cp card_p5.kicad_dru "$R/card17.kicad_dru"
$K python3 /w/work/warmfilter2.py /w/run/card17.kicad_pcb /w/work/warm_src.json /w/run/warm_f.json "$WDROP" 2>&1 | q \
  | tee "$R/warmfilter.log" | head -1
# 2. signals (warm)
python3 -I mkplan_p4.py "$R/plan_m1.json" $LAYERS --drop $DROP --warm /w/run/warm_f.json --tmax $TMAX1 --passes 20 \
  --max_rip 40 --seed $SEED1 --noise 0.2 --extra "$J1V" | q
python3 -I ripusb.py "$R/plan_m1.json" | q
python3 -I esdzones.py "$R/plan_m1.json" "$R/card17.json" | q
timeout 595 $K nice -n 19 python3 /w/work/route22.py /w/run/card17.kicad_pcb /w/run/plan_m1.json /w/run/m1.kicad_pcb 2>&1 \
  | q | tee "$R/route1.log" | tail -1
$K python3 /w/work/dumproutes.py /w/run/m1.kicad_pcb /w/run/warm_m1.json 2>&1 | q
# 3. GND stubs; keep them, drop the signals
$K python3 /w/work/post16.py /w/run/m1.kicad_pcb /w/run/card17.json /w/run/m1s.kicad_pcb 4.5 pads 2>&1 | q \
  | tee "$R/post_pads.log"
$K python3 /w/work/fixstubs.py /w/run/m1s.kicad_pcb /w/run/card17s.kicad_pcb 2>&1 | q
# 4. signals again + the GND stubs post16.py found no room for
GNDP=$(grep -o "pad vias failed .*" "$R/post_pads.log" | tr -d "[]' " | sed 's/padviasfailed//')
python3 -I mkplan_p4.py "$R/plan_x.json" $LAYERS --drop $DROP --warm /w/run/warm_m1.json --tmax $TMAX2 --max_rip 40 \
  --passes 20 --seed $SEED2 --noise 0.2 --extra "$J1V" --gnd $GNDP | q
python3 -I ripusb.py "$R/plan_x.json" | q
python3 -I esdzones.py "$R/plan_x.json" "$R/card17.json" | q
timeout 595 $K nice -n 19 python3 /w/work/route22.py /w/run/card17s.kicad_pcb /w/run/plan_x.json /w/run/x.kicad_pcb 2>&1 \
  | q | tee "$R/route2.log" | tail -1
# 5. trims and silk (twice: a one-layer via turned into tracks leaves a dangling end), then GND stitching and fill
$K python3 /w/work/post_a17.py /w/run/x.kicad_pcb /w/run/xa0.kicad_pcb 2>&1 | q | tail -1
$K python3 /w/work/post_a17.py /w/run/xa0.kicad_pcb /w/run/xa.kicad_pcb 2>&1 | q | tail -1
for f in xa xp; do cp card_p5.kicad_dru "$R/$f.kicad_dru"; cp rules18.kicad_pro "$R/$f.kicad_pro"; done
$K python3 /w/work/post16.py /w/run/xa.kicad_pcb /w/run/card17.json /w/run/xp.kicad_pcb 4.5 2>&1 | q
# 6. the silkscreen, the LCSC numbers and the models' paths; the card's files beside this folder
N=ErgoCai_nRF52840_Card_2x25
sed 's#"/w/run/models/#"${KIPRJMOD}/models/#' "$R/xp.kicad_pcb" > "$R/xm.kicad_pcb"
docker run --rm --platform linux/amd64 --user "$(id -u):$(id -g)" -e HOME=/tmp -v "$T":/w/tools:ro -v "$R":/w/run -w /w \
  kicad/kicad:9.0.2 python3 /w/tools/silk_min.py /w/run/xm.kicad_pcb /w/run/xs.kicad_pcb 2>&1 | q | tail -1
python3 -I "$T/part_fields.py" lcsc.json "$R/xs.kicad_pcb" "$C/$N.kicad_pcb"
sed "s#\"filename\": \"xp.kicad_pro\"#\"filename\": \"$N.kicad_pro\"#" "$R/xp.kicad_pro" > "$C/$N.kicad_pro"
cp card_p5.kicad_dru "$C/$N.kicad_dru"
rm -rf "$C/models"; cp -r "$R/models" "$C/models"
# DRC: a count per type and the unconnected items
docker run --rm --platform linux/amd64 --user "$(id -u):$(id -g)" -e HOME=/tmp -v "$C":/w/card -v "$R":/w/run -w /w \
  kicad/kicad:9.0.2 kicad-cli pcb drc --severity-all -o /w/run/$N.drc.rpt /w/card/$N.kicad_pcb > /dev/null 2>&1
grep -E "^\[" "$R/$N.drc.rpt" | sed 's/\].*/]/' | sort | uniq -c | sort -rn
grep -E "Found" "$R/$N.drc.rpt"
