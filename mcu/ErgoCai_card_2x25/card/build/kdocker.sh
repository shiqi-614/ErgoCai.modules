#!/bin/bash
# kdocker.sh <cmd...>: run a command in kicad/kicad:9.0.2 (linux/amd64) as me, this folder at /w/work and its lib/ at
# /w/lib (read-only), the run directory R (build.sh's) at /w/run. PYTHONHASHSEED=0: the scripts' set orders.
B=$(cd "$(dirname "$0")" && pwd)
exec timeout 1800 docker run --rm --platform linux/amd64 -e PYTHONHASHSEED=0 -e ASTAR_SO=/w/run/astar.so \
  --user "$(id -u):$(id -g)" -e HOME=/tmp -v "$B":/w/work:ro -v "$B/lib":/w/lib:ro -v "${R:?run directory}":/w/run \
  -w /w kicad/kicad:9.0.2 "$@"
