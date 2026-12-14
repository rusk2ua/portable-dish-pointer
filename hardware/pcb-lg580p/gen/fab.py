"""Write every output listed in SPEC.md for the routed board.

- fab/sensor-head-lg580p-revA-gerbers.zip   Gerbers + Excellon drill (JLCPCB's KiCad settings)
- fab/sensor-head-lg580p-revA-print-letter.pdf   1:1 pads, outlines and labels on US Letter, 100 mm scale bar
- sensor-head-lg580p-revA-schematic.pdf
- img/sensor-head-lg580p-top.png, img/sensor-head-lg580p-bottom.png   3D renders
- sensor-head-lg580p-bom.csv

usage: fab.py <hardware/pcb-lg580p dir>      (KiCad's bundled Python: it imports pcbnew)
"""
import csv
import os
import shutil
import subprocess
import sys
import tempfile
import zipfile
from collections import OrderedDict

import pcbnew

import design as D

KC = "/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli"
d = os.path.abspath(sys.argv[1])
pcb = os.path.join(d, "sensor-head-lg580p.kicad_pcb")
sch = os.path.join(d, "sensor-head-lg580p.kicad_sch")
tag = f"sensor-head-lg580p-rev{D.REV}"
fab = os.path.join(d, "fab")
img = os.path.join(d, "img")
os.makedirs(fab, exist_ok=True)
os.makedirs(img, exist_ok=True)
tmp = tempfile.mkdtemp()


def run(*a):
    r = subprocess.run(a, capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stdout, r.stderr)
        raise SystemExit(f"failed: {' '.join(a[:4])}")
    return r.stdout


# ------------------------------------------------------------------ Gerbers + drill (JLCPCB)
g = os.path.join(tmp, "gerbers")
os.makedirs(g)
run(KC, "pcb", "export", "gerbers", "--layers",
    "F.Cu,B.Cu,F.SilkS,B.SilkS,F.Mask,B.Mask,Edge.Cuts",
    "--subtract-soldermask", "--check-zones", "-o", g + "/", pcb)
run(KC, "pcb", "export", "drill", "--format", "excellon", "--excellon-units", "mm",
    "--excellon-zeros-format", "decimal", "--excellon-oval-format", "alternate",
    "--generate-map", "--map-format", "gerberx2", "-o", g + "/", pcb)
zpath = os.path.join(fab, f"{tag}-gerbers.zip")
with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
    for f in sorted(os.listdir(g)):
        if f.endswith((".gbrjob",)):
            continue
        z.write(os.path.join(g, f), f)
print("gerbers:", ", ".join(sorted(os.listdir(g))))

# ------------------------------------------------------------------ schematic PDF
run(KC, "sch", "export", "pdf", "-o", os.path.join(d, f"{tag}-schematic.pdf"), sch)

# ------------------------------------------------------------------ 1:1 print on US Letter with a 100 mm scale bar
b = pcbnew.LoadBoard(pcb)
L = pcbnew.User_1
OX, OY = 100.0, 50.0           # board top-left on the page (make_pcb.py); Letter is 215.9 x 279.4 mm
bb = b.GetBoardEdgesBoundingBox()
bw, bh = pcbnew.ToMM(bb.GetWidth()), pcbnew.ToMM(bb.GetHeight())
# move everything so the board is centered across the page, 45 mm down
dx = pcbnew.FromMM((215.9 - bw) / 2 - OX)
dy = pcbnew.FromMM(45.0 - OY)
b.Move(pcbnew.VECTOR2I(dx, dy))
x0, y0 = (215.9 - bw) / 2, 45.0


def P(x, y):
    return pcbnew.VECTOR2I(pcbnew.FromMM(x), pcbnew.FromMM(y))


def line(a, c, w=0.3):
    s = pcbnew.PCB_SHAPE(b, pcbnew.SHAPE_T_SEGMENT)
    s.SetStart(P(*a))
    s.SetEnd(P(*c))
    s.SetLayer(L)
    s.SetWidth(pcbnew.FromMM(w))
    b.Add(s)


def txt(s, x, y, size=3.0, just="l"):
    t = pcbnew.PCB_TEXT(b)
    t.SetText(s)
    t.SetPosition(P(x, y))
    t.SetLayer(L)
    t.SetTextSize(P(size, size))
    t.SetTextThickness(pcbnew.FromMM(size * 0.12))
    if just == "l":
        t.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_LEFT)
    b.Add(t)


txt(f"{D.TITLE} Rev {D.REV} ({D.DATE})", 18, 14, 3.5)
txt("Full-size fit check", 18, 20, 3.0)
txt("Print at 100% (Actual size) on US Letter, then measure the bar below.", 18, 27, 2.4)
txt("It must be exactly 100 mm. If not, the printer is scaling: don't use the print.", 18, 32, 2.4)
yb = y0 + bh + 22
bx = (215.9 - 100) / 2
line((bx, yb), (bx + 100, yb), 0.4)
for i in range(11):
    line((bx + 10 * i, yb), (bx + 10 * i, yb - (4 if i % 5 == 0 else 2.5)), 0.3)
txt("0", bx - 1, yb + 5, 2.6)
txt("50", bx + 48.5, yb + 5, 2.6)
txt("100 mm", bx + 97, yb + 5, 2.6)
txt(f"Board outline {bw:.0f} x {bh:.0f} mm. SparkFun header rows (J5/J6) 40.64 mm apart.", 18, yb + 14, 2.4)
txt("DIP-24 rows 15.24 mm (0.6 in) apart.", 18, yb + 19, 2.4)
txt("Push the module pins through the pad dots into foam to check each footprint.",
    18, yb + 24, 2.4)
tb = os.path.join(tmp, "print.kicad_pcb")
b.Save(tb)
import re
t = open(tb).read()
t = re.sub(r'\(paper "[^"]*"( portrait)?\)', '(paper "USLetter" portrait)', t, count=1)
open(tb, "w").write(t)
run(KC, "pcb", "export", "pdf", "--layers", "F.Mask,F.SilkS,Edge.Cuts,User.1", "--mode-single",
    "--black-and-white", "--drill-shape-opt", "2", "--scale", "1",
    "-o", os.path.join(fab, f"{tag}-print-letter.pdf"), tb)

# ------------------------------------------------------------------ renders
for side in ("top", "bottom"):
    run(KC, "pcb", "render", "--side", side, "--width", "1800", "--height", "1640", "--quality", "high",
        "--background", "opaque", "-o", os.path.join(img, f"sensor-head-lg580p-{side}.png"), pcb)

# ------------------------------------------------------------------ BOM
rows = OrderedDict()
for p in D.PARTS:
    if p["ref"].startswith(("H", "JP")):
        continue
    dnp = bool(p["fields"].get("dnp"))
    key = (p["value"], p["footprint"].split(":")[1], p["fields"].get("Part", ""), dnp)
    rows.setdefault(key, []).append(p["ref"])
extra = [
    (1, "GNSS", "SparkFun GPS-28019 Quad-band GNSS RTK Breakout (LG580P), plugs into J5/J6", ""),
    (2, "GNSS headers", "Straight male headers soldered to the SparkFun board: 1x9 and 1x10, 0.1 in", ""),
    (4, "H5-H8", "11 mm M3 (or 4-40 x 7/16 in) standoffs and screws for the SparkFun board", ""),
    (1, "U4 adapter", "STEVAL-MKI209V1K kit: STEVAL-MKIGIB2V1 DIL24 adapter plugs into U4; sensor board on ST's flat cable", ""),
    (4, "H1-H4", "M3 (or #4-40) standoffs and screws for the corners", ""),
]
with open(os.path.join(d, "sensor-head-lg580p-bom.csv"), "w", newline="") as f:
    w = csv.writer(f)
    w.writerow([f"{D.TITLE} Rev {D.REV} ({D.DATE})", "", "", "", ""])
    w.writerow(["Qty", "Refs", "Value", "Footprint", "Part / notes"])

    def order(r):
        a = r.rstrip("0123456789")
        return (a, int(r[len(a):] or 0))
    for (val, fpn, part, dnp), refs in sorted(rows.items(), key=lambda kv: order(sorted(kv[1], key=order)[0])):
        refs = sorted(refs, key=order)
        w.writerow([0 if dnp else len(refs), " ".join(refs), val, fpn, ("DNP. " if dnp else "") + part])
    w.writerow([])
    w.writerow(["Qty", "Item", "Not on the board, needed to build it", "", ""])
    for q, item, part, _ in extra:
        w.writerow([q, item, part, "", ""])
shutil.rmtree(tmp)
print("outputs written")
