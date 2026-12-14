#!/bin/zsh
# Rebuild the sensor-head board from gen/design.py: schematic, ERC, board, routing, DRC, outputs.
# Needs KiCad 10 (macOS app bundle) only. Run from anywhere.
set -e
cd "$(dirname "$0")"
APP=/Applications/KiCad/KiCad.app/Contents
KC=$APP/MacOS/kicad-cli
KP=$APP/Frameworks/Python.framework/Versions/Current/bin/python3
SS=$APP/SharedSupport
SEED=${1:-1}
mkdir -p reports
python3 gen/make_fp.py $SS/footprints
python3 gen/make_sch.py sensor-head.kicad_sch $SS/symbols
python3 gen/project.py sensor-head.kicad_pro
$KC sch upgrade sensor-head.kicad_sch
$KC sch erc --severity-all -o reports/sensor-head-erc.rpt sensor-head.kicad_sch
$KC sch export netlist -o reports/sensor-head.net sensor-head.kicad_sch
(cd gen && $KP make_pcb.py ../reports/sensor-head.net ../sensor-head.kicad_pcb $SS/footprints)
(cd gen && $KP route.py ../sensor-head.kicad_pcb $SEED)
$KC pcb drc --schematic-parity --severity-all -o reports/sensor-head-drc.rpt sensor-head.kicad_pcb
grep -E "Found|\*\*" reports/sensor-head-erc.rpt reports/sensor-head-drc.rpt || true
(cd gen && $KP fab.py ..)
