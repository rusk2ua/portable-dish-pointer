"""Build the unrouted board, hardware/pcb-lg580p/sensor-head-lg580p.kicad_pcb, from the schematic's netlist.

Footprints, values, symbol links and pad nets all come from the netlist that
kicad-cli exports from sensor-head-lg580p.kicad_sch, so the board and schematic agree.
This script only adds what the schematic doesn't say: where each part goes,
the outline, keep-outs, silkscreen and the GND pours (filled by route.py).

usage: make_pcb.py <netlist.net> <out.kicad_pcb> <footprint dir>
Run with KiCad's bundled Python (it imports pcbnew).
Coordinates are mm from the board's top-left corner, y down.
"""
import math
import os
import sys

import pcbnew

import design as D
from sexpr import find, first, parse

NETLIST, OUT, FPDIR = sys.argv[1], sys.argv[2], sys.argv[3]
HERE = os.path.dirname(os.path.abspath(__file__))
PROJLIB = os.path.join(HERE, "..", "sensor-head-lg580p.pretty")

W, H = 100.0, 90.0
OX, OY = 100.0, 50.0           # where the board sits on the KiCad page

# ref -> (x, y, rotation). Rotation is counterclockwise, as KiCad shows it.
# SparkFun GPS-28019 (SPEC.md): outline x SX0..SX1, y SY0..SY1, antenna edge on the right.
# Its SMA jacks stick out ~7.5 mm past SX1 and end flush with the right board edge (x = 100).
SX1 = W - 7.5
SX0, SY0 = SX1 - 50.8, 10.0
SY1 = SY0 + 43.18
J5X, J5Y = SX0 + 13.97, SY0 + 1.27          # J5 pin 1, the origin of the SPEC.md table
SMA_Y = (J5Y + 10.80, J5Y + 29.85)
USB_Y = J5Y + 29.2
PLACE = {
    # SparkFun headers: footprints run pin 1 -> n along +y; turned 90 degrees they run along +x
    "J5": (J5X, J5Y, 90),
    "J6": (J5X, J5Y + 40.64, 90),
    "H5": (J5X - 11.43, J5Y + 1.27, 0), "H6": (J5X + 34.29, J5Y + 1.27, 0),
    "H7": (J5X - 11.43, J5Y + 39.37, 0), "H8": (J5X + 34.29, J5Y + 39.37, 0),
    # power in, top left; wire entry of J1 faces the left edge
    "J1": (6.0, 12.0, 270),
    "D1": (27.24, 5.0, 180),
    "C1": (20.5, 13.0, 0),
    "U1": (11.0, 38.0, 270),
    "FB1": (24.5, 52.6, 90),
    "C2": (24.0, 57.6, 0),
    "D2": (4.0, 57.6, 0),
    "R1": (9.5, 57.6, 0),
    # under the SparkFun outline, between its header rows: low parts only
    "C4": (58.0, 21.0, 0),
    "U2": (66.0, 21.0, 0),
    "C5": (74.0, 21.0, 0),
    "C3": (58.0, 28.0, 0),
    "R2": (58.0, 33.0, 0),
    "R3": (58.0, 37.0, 0),
    # bottom strip
    "J3": (14.52, 66.75, 270),
    "C7": (24.0, 75.0, 90),
    "U4": (31.0, 83.0, 90),
    "JP1": (40.0, 64.6, 0),
    "C6": (62.7, 85.0, 90),
    "U3": (66.5, 87.0, 90),
    "J4": (10.0, 87.0, 90),
    "R4": (20.6, 83.0, 0),
    "R5": (20.6, 87.0, 0),
    "H1": (4.0, 4.0, 0), "H2": (96.0, 4.0, 0), "H3": (4.0, 86.0, 0), "H4": (96.0, 86.0, 0),
}
TP_X0, TP_DX = 34.0, 4.6
for i in range(len(D.TPS)):          # test points in a row along the top edge
    PLACE[f"TP{i + 1}"] = (TP_X0 + TP_DX * i, 4.0, 0)


def mm(v):
    return pcbnew.FromMM(v)


def pt(x, y):
    return pcbnew.VECTOR2I(mm(OX + x), mm(OY + y))


# ------------------------------------------------------------------ netlist
net_tree = parse(open(NETLIST).read())
comps = {}
for c in find(first(net_tree, "components"), "comp"):
    ref = first(c, "ref")[1]
    props = {first(p, "name")[1]: (first(p, "value") or [None, ""])[1] for p in find(c, "property")}
    fields = {first(f, "name")[1]: (f[2] if len(f) > 2 else "") for f in find(first(c, "fields") or [], "field")}
    comps[ref] = dict(value=first(c, "value")[1], footprint=first(c, "footprint")[1],
                      tstamp=first(c, "tstamps")[1], props=props, fields=fields)
pad_net = {}
for n in find(first(net_tree, "nets"), "net"):
    name = first(n, "name")[1]
    for node in find(n, "node"):
        pad_net[(first(node, "ref")[1], first(node, "pin")[1])] = name

# ------------------------------------------------------------------ board
b = pcbnew.BOARD()
ds = b.GetDesignSettings()
ds.SetCopperLayerCount(2)
ds.m_TrackMinWidth = mm(0.2)
ds.m_MinClearance = mm(0.2)
ds.m_ViasMinSize = mm(0.6)
ds.m_MinThroughDrill = mm(0.3)
ds.m_CopperEdgeClearance = mm(0.5)
ds.m_HoleToHoleMin = mm(0.5)
nc = ds.m_NetSettings.GetDefaultNetclass()
nc.SetTrackWidth(mm(0.25))
nc.SetClearance(mm(0.2))
nc.SetViaDiameter(mm(0.7))
nc.SetViaDrill(mm(0.35))

nets = {}


def net(name):
    if name not in nets:
        ni = pcbnew.NETINFO_ITEM(b, name)
        b.Add(ni)
        nets[name] = ni
    return nets[name]


for name in sorted(set(pad_net.values())):
    net(name)


def seg(a, c, layer=pcbnew.Edge_Cuts, width=0.1):
    s = pcbnew.PCB_SHAPE(b, pcbnew.SHAPE_T_SEGMENT)
    s.SetStart(pt(*a))
    s.SetEnd(pt(*c))
    s.SetLayer(layer)
    s.SetWidth(mm(width))
    b.Add(s)


def rect(x0, y0, x1, y1, layer=pcbnew.F_SilkS, width=0.15):
    for a, c in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):
        seg(a, c, layer, width)


def text(s, x, y, size=1.0, layer=pcbnew.F_SilkS, rot=0, just="c", bold=False):
    t = pcbnew.PCB_TEXT(b)
    t.SetText(s)
    t.SetPosition(pt(x, y))
    t.SetLayer(layer)
    t.SetTextSize(pcbnew.VECTOR2I(mm(size), mm(size)))
    t.SetTextThickness(mm(max(0.15, size * (0.2 if bold else 0.15))))
    if rot:
        t.SetTextAngleDegrees(rot)
    if just == "l":
        t.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_LEFT)
    elif just == "r":
        t.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_RIGHT)
    if layer == pcbnew.B_SilkS:
        t.SetMirrored(True)
    b.Add(t)


def keepout_circle(x, y, r):
    """Copper keep-out (no pour, tracks or vias) on both layers."""
    z = pcbnew.ZONE(b)
    z.SetIsRuleArea(True)
    z.SetDoNotAllowZoneFills(True)
    z.SetDoNotAllowTracks(True)
    z.SetDoNotAllowVias(True)
    z.SetDoNotAllowPads(False)
    z.SetDoNotAllowFootprints(False)
    ls = pcbnew.LSET()
    ls.AddLayer(pcbnew.F_Cu)
    ls.AddLayer(pcbnew.B_Cu)
    z.SetLayerSet(ls)
    ol = z.Outline()
    ol.NewOutline()
    for k in range(32):
        v = pt(x + r * math.cos(2 * math.pi * k / 32), y + r * math.sin(2 * math.pi * k / 32))
        ol.Append(v.x, v.y)
    b.Add(z)


rect(0, 0, W, H, pcbnew.Edge_Cuts, 0.1)

# ------------------------------------------------------------------ footprints
for ref, c in sorted(comps.items()):
    lib, name = c["footprint"].split(":")
    path = PROJLIB if lib == "sensor-head" else f"{FPDIR}/{lib}.pretty"
    fp = pcbnew.FootprintLoad(path, name)
    assert fp, c["footprint"]
    fp.SetFPID(pcbnew.LIB_ID(lib, name))
    fp.SetReference(ref)
    fp.SetValue(c["value"])
    fp.SetPath(pcbnew.KIID_PATH("/" + c["tstamp"]))
    fp.SetSheetname("Root")
    fp.SetSheetfile("sensor-head-lg580p.kicad_sch")
    if "dnp" in c["props"]:
        fp.SetDNP(True)
    if "exclude_from_bom" in c["props"]:
        fp.SetExcludedFromBOM(True)
    for k, v in c["fields"].items():
        if k not in ("Footprint", "Datasheet", "Description"):
            fp.SetField(k, v)
            f = fp.GetField(k)
            f.SetVisible(False)
            f.SetLayer(pcbnew.F_Fab)
    fp.Value().SetVisible(False)
    x, y, r = PLACE[ref]
    b.Add(fp)
    fp.SetPosition(pt(x, y))
    if r:
        fp.SetOrientationDegrees(r)
    # reference designators: kept small, placed by hand below where they help
    fp.Reference().SetVisible(False)
    for pad in fp.Pads():
        n = pad_net.get((ref, pad.GetNumber()))
        if n:
            pad.SetNet(nets[n])

# copper keep-outs: corner holes and the SparkFun board's four standoff holes, 7.6 mm across
for ref in ("H1", "H2", "H3", "H4", "H5", "H6", "H7", "H8"):
    x, y, _ = PLACE[ref]
    keepout_circle(x, y, 3.8)
    c = pcbnew.PCB_SHAPE(b, pcbnew.SHAPE_T_CIRCLE)
    c.SetCenter(pt(x, y))
    c.SetEnd(pt(x + 3.5, y))
    c.SetLayer(pcbnew.F_SilkS)
    c.SetWidth(mm(0.15))
    b.Add(c)


# ------------------------------------------------------------------ silkscreen
F = pcbnew.F_SilkS
# power in
text("13.8V IN", 5.5, 21.4, 1.0, bold=True)
text("+", 13.0, 12.0, 1.5, bold=True)
text("-", 13.0, 17.08, 1.5, bold=True)
text("J1", 13.0, 9.6, 0.8)
text("D1 SB540", 19.6, 1.6, 0.8)
text("C1", 20.5 + 1.75, 18.4, 0.8)
text("+5V", 1.5, 55.0, 0.8, just="l")
text("D2", 4.0, 60.6, 0.8)
text("R1 2k2", 13.3, 60.6, 0.8)
text("C2", 25.0, 61.4, 0.8)
text("FB1", 27.6, 48.8, 0.8, rot=90)
# the SparkFun board: outline, SMA bodies (ending at the board edge), USB-C cable zone
# outline, broken where the J5/J6 socket silkscreen would cross it
gap0, gap1 = J5X - 1.6, J5X + 22.86 + 1.6
for y in (SY0, SY1):
    seg((SX0, y), (gap0, y), pcbnew.F_SilkS, 0.15)
    seg((gap1, y), (SX1, y), pcbnew.F_SilkS, 0.15)
seg((SX0, SY0), (SX0, SY1), pcbnew.F_SilkS, 0.15)
seg((SX1, SY0), (SX1, SY1), pcbnew.F_SilkS, 0.15)
for y in SMA_Y:
    rect(SX1, y - 3.2, W - 0.3, y + 3.2)
    text("SMA", SX1 + 3.6, y, 0.8, rot=90)
rect(SX0 - 2.0, USB_Y - 4.5, SX0, USB_Y + 4.5, width=0.12)
text("USB-C", SX0 - 1.0, USB_Y, 0.7, rot=90)
text("keep tall parts out: USB cable", SX0 - 9.0, USB_Y - 6.0, 0.7)
text("SparkFun GPS-28019 (LG580P), antenna edge ->", 67.0, 43.5, 0.9, bold=True)
text("on J5/J6, 11 mm standoffs: parts under 8 mm only in this outline", 67.0, 45.2, 0.6)
for i, nm in enumerate(["GND", "5V", "3V3", "TX2", "RX2", "CS", "PICO", "POCI", "SCK"]):
    text(nm, J5X + 2.54 * i, J5Y + 1.8, 0.6, rot=90, just="r")
for i, nm in enumerate(["GND", "3V3", "SDA", "SCL", "SRDY", "RTK", "PPS", "RST", "EN", "EVT"]):
    text(nm, J5X + 2.54 * i, J5Y + 40.64 - 1.8, 0.6, rot=90, just="l")
text("J5", J5X - 2.6, J5Y, 0.8)
text("J6", J5X - 2.6, J5Y + 40.64, 0.8)
text("C4", 60.5, 18.6, 0.7)
text("U2 MCP1700", 68.5, 24.4, 0.7)
text("C5", 76.5, 18.6, 0.7)
text("C3", 60.5, 25.6, 0.7)
text("R2 SDA 4k7", 61.8, 31.0, 0.7)
text("R3 SCL 4k7", 61.8, 39.2, 0.7)
# cable
text("TO CoreS3 SE", 9.0, 80.6, 0.9, bold=True)
text("Cat6 T568B", 9.0, 82.1, 0.8)
text("J3", 20.6, 64.6, 0.8)
# I2C expansion and DNP pull-ups
for i, nm in enumerate(["SDA", "SCL", "3V3", "GND"]):
    text(nm, 10.0 + 2.54 * i, 85.4, 0.7, rot=90, just="l")
text("J4 I2C", 14.0, 89.3, 0.7)
text("R4 R5 DNP", 24.4, 89.3, 0.7)
# IIS2ICLX adapter
text("U4 IIS2ICLX (STEVAL DIL24)", 45.0, 75.0, 1.0, bold=True)
text("pin 1", 31.0, 86.3, 0.8)
text("C7", 21.6, 72.5, 0.8, rot=90)
text("JP1 SA0: left pair bridged = 0x6A", 42.6, 64.6, 0.7, just="l")
# BNO085 module: lies flat above the socket, chip up
for i, nm in enumerate(["VCC", "GND", "SCL", "SDA", "AD0", "CS", "INT", "RST", "PS1", "PS0"]):
    text(nm, 66.5 + 2.54 * i, 84.8, 0.7, rot=90, just="l")
text("U3 GY-BNO08X (BNO085)", 78.0, 74.0, 1.0, bold=True)
text("module lies flat here, chip up", 78.0, 76.0, 0.8)
text("pin 1", 64.8, 89.3, 0.7)
text("C6", 62.7, 78.3, 0.7)
# test points
for i, n in enumerate(D.TPS):
    x = TP_X0 + TP_DX * i
    text(n.replace("I2C_", "").replace("LG_", "LG ").replace("BNO_", "BNO ").replace("IIS_", ""),
         x, 6.9, 0.65)
    text(f"TP{i + 1}", x, 1.3, 0.6)
# identification
text("portable-dish-pointer sensor head", 80.0, 30.0, 0.9, bold=True)
text(f"LG580P option  Rev {D.REV}", 80.0, 31.8, 0.9)
text(D.DATE, 80.0, 33.5, 0.8)
text("github.com/rusk2ua", 80.0, 35.2, 0.7)
text("JLCJLCJLCJLC", 80.0, 38.5, 0.8)
text(f"sensor head LG580P Rev {D.REV}", 50.0, 88.6, 0.8, layer=pcbnew.B_SilkS)

# ------------------------------------------------------------------ GND pour on both layers (filled after routing)
for layer in (pcbnew.F_Cu, pcbnew.B_Cu):
    z = pcbnew.ZONE(b)
    z.SetLayer(layer)
    z.SetNet(nets["GND"])
    z.SetLocalClearance(mm(0.3))
    z.SetMinThickness(mm(0.25))
    z.SetThermalReliefGap(mm(0.4))
    z.SetThermalReliefSpokeWidth(mm(0.5))
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
    z.SetAssignedPriority(0)
    ol = z.Outline()
    ol.NewOutline()
    for x, y in ((0, 0), (W, 0), (W, H), (0, H)):
        v = pt(x, y)
        ol.Append(v.x, v.y)
    b.Add(z)

b.Save(OUT)
print(f"wrote {OUT}: {len(comps)} footprints, {len(nets)} nets")
