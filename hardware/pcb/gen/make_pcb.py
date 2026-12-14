"""Build the unrouted board, hardware/pcb/sensor-head.kicad_pcb, from the schematic's netlist.

Footprints, values, symbol links and pad nets all come from the netlist that
kicad-cli exports from sensor-head.kicad_sch, so the board and schematic agree.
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
PROJLIB = os.path.join(HERE, "..", "sensor-head.pretty")

W, H = 100.0, 90.0
OX, OY = 100.0, 50.0           # where the board sits on the KiCad page

# ref -> (x, y, rotation). Rotation is counterclockwise, as KiCad shows it.
# The Uno footprint is turned 180 degrees: its USB/jack end (where the simpleRTK3B's
# connectors are) on the right-hand edge, its outline x 30.4-99.0, y 8.5-61.8.
PLACE = {
    "A1": (70.36, 59.30, 180),
    # power in, top left; wire entry of J1 faces the left edge
    "J1": (6.0, 12.0, 270),
    "D1": (27.24, 5.0, 180),
    "C1": (20.5, 13.0, 0),
    "U1": (11.0, 38.0, 270),
    "FB1": (24.5, 52.6, 90),
    "C2": (24.0, 57.6, 0),
    "D2": (4.0, 57.6, 0),
    "R1": (9.5, 57.6, 0),
    "J2": (27.5, 23.5, 0),
    # under the Uno outline: low parts only
    "C3": (52.0, 54.0, 0),
    "U2": (66.0, 53.0, 0),
    "C4": (61.0, 47.5, 0),
    "C5": (69.0, 47.5, 0),
    "R2": (36.0, 46.0, 0),
    "R3": (36.0, 50.0, 0),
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
for i in range(12):                 # test points in a row along the top edge
    PLACE[f"TP{i + 1}"] = (34.0 + 5.0 * i, 4.0, 0)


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
    fp.SetSheetfile("sensor-head.kicad_sch")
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

# copper keep-outs: corner holes and the Uno's own four standoff holes, 7.6 mm across
for ref in ("H1", "H2", "H3", "H4"):
    x, y, _ = PLACE[ref]
    keepout_circle(x, y, 3.8)
    c = pcbnew.PCB_SHAPE(b, pcbnew.SHAPE_T_CIRCLE)
    c.SetCenter(pt(x, y))
    c.SetEnd(pt(x + 3.5, y))
    c.SetLayer(pcbnew.F_SilkS)
    c.SetWidth(mm(0.15))
    b.Add(c)
a1 = b.FindFootprintByReference("A1")
for pad in a1.Pads():
    if pad.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH:
        keepout_circle(pcbnew.ToMM(pad.GetPosition().x) - OX, pcbnew.ToMM(pad.GetPosition().y) - OY, 3.8)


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
# J2: pigtail from the simpleRTK3B's Pixhawk (JST-GH) port
for i, nm in enumerate(["5V", "RX", "TX", "PPS", "EXT", "GND"]):
    text(nm, 25.6, 23.5 + 2.54 * i, 0.8, just="r")
text("J2 RTK COM3", 27.5, 20.8, 0.8)
# the shield
text("simpleRTK3B Compass (Uno shield)", 64.7, 15.0, 1.2, bold=True)
text("antenna end >", 92.0, 33.0, 0.9, rot=90)
text("only parts under 5 mm tall inside this outline", 64.7, 17.3, 0.8)
text("C3", 54.5, 56.4, 0.8)
text("U2 MCP1700", 67.27, 56.2, 0.8)
text("C4", 63.5, 45.2, 0.8)
text("C5", 71.5, 45.2, 0.8)
text("R2 SDA 4k7", 39.8, 43.3, 0.8)
text("R3 SCL 4k7", 39.8, 52.2, 0.8)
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
    x = 34.0 + 5.0 * i
    text(n.replace("I2C_", "").replace("UM_", "UM ").replace("BNO_", "BNO ").replace("IIS_", ""),
         x, 6.9, 0.65)
    text(f"TP{i + 1}", x, 1.3, 0.6)
# identification
text(f"{D.TITLE}", 64.7, 26.0, 1.2, bold=True)
text(f"Rev {D.REV}  {D.DATE}", 64.7, 28.2, 1.0)
text("github.com/rusk2ua/portable-dish-pointer", 64.7, 30.2, 0.8)
text("JLCJLCJLCJLC", 64.7, 36.0, 0.8)
text(f"sensor head Rev {D.REV}", 50.0, 88.6, 0.8, layer=pcbnew.B_SilkS)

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
