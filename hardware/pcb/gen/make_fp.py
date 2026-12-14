"""Write the project footprint sensor-head:Arduino_UNO_R3_Shield.

It's KiCad's Module:Arduino_UNO_R3_WithMountingHoles without its courtyard (the
shield stands on its headers above the low parts placed inside its outline) and
without the silkscreen of the Uno's USB and power jacks, which would hang off
the board edge. Pads, holes and the board outline are unchanged.

usage: make_fp.py <KiCad footprint dir>
"""
import os
import sys

from sexpr import Q, dump, first, parse

src = os.path.join(sys.argv[1], "Module.pretty", "Arduino_UNO_R3_WithMountingHoles.kicad_mod")
dst = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "sensor-head.pretty",
                   "Arduino_UNO_R3_Shield.kicad_mod")
fp = parse(open(src).read())


def xs(node):
    out = []
    for n in node:
        if isinstance(n, list):
            if n[0] in ("start", "end", "center", "mid", "xy"):
                out.append(float(n[1]))
            else:
                out += xs(n)
    return out


keep = []
for n in fp:
    if isinstance(n, list) and n[0].startswith("fp_"):
        layer = first(n, "layer")
        layer = layer[1] if layer else ""
        if layer.endswith("CrtYd"):
            continue
        if layer == "F.SilkS" and xs(n) and min(xs(n)) < -28.5:
            continue
    keep.append(n)
keep[1] = Q("Arduino_UNO_R3_Shield")
descr = first(keep, "descr")
if descr:
    descr[1] = Q("Arduino Uno R3 shield footprint, from Module:Arduino_UNO_R3_WithMountingHoles with no "
                 "courtyard (the shield stands above low parts) and no USB/jack silkscreen")
open(dst, "w").write(dump(keep) + "\n")
print("wrote", dst)
