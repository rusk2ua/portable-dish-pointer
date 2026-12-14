"""Hole-by-hole drawing of the sensor-head prototype on an ElectroCookie half-size board.

Same drawing style as the remtlm prototype drawings (rusk2ua/remkey docs/prototype).

ElectroCookie half-size solderable breadboard (88.9 x 52.1 mm): rows 1-30; in each row
A-E are joined and F-J are joined (separately). Two rail strips run the full length on
each long side. In this build:
  outer left rail  = GND        inner left rail  = +5 V
  inner right rail = +3.3 V     outer right rail = GND
Holes are named the way they're printed on the board (C12 is row 12, column C).

Regenerate:  python3 hardware/prototype/make_proto.py hardware/prototype
             python3 hardware/prototype/make_proto.py hardware/prototype-lg580p --variant lg580p
Two GNSS options share everything except the GNSS hookup (section 7 of the notes):
  um982  = ArduSimple simpleRTK3B Compass, via its JST-GH 6-pin Pixhawk port (COM3, PPS)
  lg580p = SparkFun GPS-28019 (Quectel LG580P), via a wire harness from its PTH pins (UART2, PPS)
The script also runs a net check (every strip carries one net, no hole used twice) and
stops with an error if the drawing contradicts itself.
"""
import os
import sys
from xml.sax.saxutils import escape

U = 26                                   # px per 0.1 in
ROWS = 30
COLX = {c: i for i, c in enumerate("ABCDE")} | {c: i + 7 for i, c in enumerate("FGHIJ")}
RAILX = {"LG": -3.2, "L5": -1.9, "R3": 12.9, "RG": 14.2}
RAILNET = {"LG": "GND", "L5": "+5V", "R3": "+3V3", "RG": "GND"}
RAILCOL = {"LG": "#222222", "L5": "#c62828", "R3": "#ef6c00", "RG": "#222222"}
COL = {"5v": "#c62828", "3v3": "#ef6c00", "gnd": "#222222", "vin": "#8e24aa", "sig": "#1f5fbf",
       "i2c": "#00897b", "jump": "#8a8a8a", "part": "#2e7d32", "gps": "#6d4c41"}


class Drawing:
    def __init__(self, title, subtitle, width=1900):
        self.title, self.subtitle, self.w = title, subtitle, width
        self.x0, self.y0 = 560, 130
        self.el, self.min_h = [], 0
        self._used = {"r": [], "l": []}

    def xy(self, hole):
        if hole[:2] in RAILX:
            return self.x0 + RAILX[hole[:2]] * U, self.y0 + (int(hole[2:]) - 1) * U
        c, r = hole[0], int(hole[1:])
        return self.x0 + COLX[c] * U, self.y0 + (r - 1) * U

    def board(self):
        x0, y0 = self.x0 - 4.6 * U, self.y0 - 50
        w, h = 20.2 * U, (ROWS - 1) * U + 100
        self.el.append(f'<rect x="{x0}" y="{y0}" width="{w}" height="{h}" rx="14" fill="#1d3f7a"/>')
        for c, i in COLX.items():
            x = self.x0 + i * U
            self.el.append(f'<text x="{x}" y="{self.y0 - 24}" class="lab">{c}</text>')
            self.el.append(f'<text x="{x}" y="{self.y0 + (ROWS - 1) * U + 36}" class="lab">{c}</text>')
        for rail, rx in RAILX.items():
            x = self.x0 + rx * U
            self.el.append(f'<line x1="{x}" y1="{self.y0}" x2="{x}" y2="{self.y0 + (ROWS - 1) * U}" '
                           f'stroke="{RAILCOL[rail]}" stroke-width="9" opacity="0.45"/>')
            self.el.append(f'<text x="{x}" y="{self.y0 - 24}" class="lab" fill="#fff">{RAILNET[rail].replace("+", "")}</text>')
        for r in range(1, ROWS + 1):
            y = self.y0 + (r - 1) * U
            self.el.append(f'<text x="{self.x0 - 4.0 * U}" y="{y + 5}" class="lab">{r}</text>')
            self.el.append(f'<text x="{self.x0 + 15.0 * U}" y="{y + 5}" class="lab">{r}</text>')
            for half in ("ABCDE", "FGHIJ"):
                xa, xb = self.x0 + COLX[half[0]] * U, self.x0 + COLX[half[-1]] * U
                self.el.append(f'<line x1="{xa}" y1="{y}" x2="{xb}" y2="{y}" stroke="#d8b65a" stroke-width="7" opacity="0.35"/>')
            for c in COLX:
                x = self.x0 + COLX[c] * U
                self.el.append(f'<circle cx="{x}" cy="{y}" r="6" fill="#e9c46a" stroke="#b8902e"/>')
            for rail, rx in RAILX.items():
                self.el.append(f'<circle cx="{self.x0 + rx * U}" cy="{y}" r="5" fill="#e9c46a" stroke="#b8902e"/>')

    def outline(self, a, b, text, color="#333", dash=True, sub="", side=None, row=None):
        (x0, y0), (x1, y1) = self.xy(a), self.xy(b)
        d = ' stroke-dasharray="6,4"' if dash else ""
        self.el.append(f'<rect x="{x0 - 12}" y="{y0 - 12}" width="{x1 - x0 + 24}" height="{y1 - y0 + 24}" rx="5" '
                       f'fill="{color}" opacity="0.45" stroke="#fff"{d}/>')
        if side:
            right = side == "r"
            ly = self.y0 + (row - 1) * U
            bx = x1 + 12 if right else x0 - 12
            ex = self.x0 + (15.6 * U + 40 if right else -4.8 * U - 40)
            self.el.append(f'<polyline points="{bx},{ly} {ex},{ly}" fill="none" stroke="{color}" stroke-width="2" stroke-dasharray="3,3"/>')
            anchor, tx = ("start", ex + 8) if right else ("end", ex - 8)
            self.el.append(f'<text x="{tx}" y="{ly + 1}" class="sm" font-weight="bold" fill="{color}" text-anchor="{anchor}">{escape(text)}</text>')
            if sub:
                self.el.append(f'<text x="{tx}" y="{ly + 17}" class="tiny" fill="{color}" text-anchor="{anchor}">{escape(sub)}</text>')
            self._used[side] += [ly, ly + 16]
            return
        self.el.append(f'<text x="{(x0 + x1) / 2}" y="{(y0 + y1) / 2 - 2}" class="sm" fill="#fff" text-anchor="middle">{escape(text)}</text>')
        if sub:
            self.el.append(f'<text x="{(x0 + x1) / 2}" y="{(y0 + y1) / 2 + 15}" class="tiny" fill="#fff" text-anchor="middle">{escape(sub)}</text>')

    def pin(self, hole, text, color="#555", side="l"):
        x, y = self.xy(hole)
        self.el.append(f'<rect x="{x - 8}" y="{y - 8}" width="16" height="16" fill="{color}"/>')
        if text:
            tx = x - 13 if side == "l" else x + 13
            anchor = "end" if side == "l" else "start"
            self.el.append(f'<text x="{tx}" y="{y + 4}" class="tiny" fill="#fff" text-anchor="{anchor}">{escape(text)}</text>')

    def part(self, a, b, text, color=COL["part"], standing=False, shape="rect"):
        (x1, y1), (x2, y2) = self.xy(a), self.xy(b)
        self.el.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#ddd" stroke-width="3"/>')
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        vertical = abs(y2 - y1) > abs(x2 - x1)
        if shape == "circle":
            self.el.append(f'<circle cx="{mx}" cy="{my}" r="11" fill="{color}" stroke="#fff"/>')
        else:
            bw, bh = (16, 16) if standing else ((12, 30) if vertical else (30, 12))
            self.el.append(f'<rect x="{mx - bw / 2}" y="{my - bh / 2}" width="{bw}" height="{bh}" rx="3" fill="{color}" stroke="#fff"/>')
        for x, y in ((x1, y1), (x2, y2)):
            self.el.append(f'<circle cx="{x}" cy="{y}" r="4" fill="#ddd"/>')
        if text:
            self.el.append(f'<text x="{mx + 14}" y="{my - 6}" class="tiny" fill="#fff">{escape(text)}</text>')

    def jumper(self, a, b, color=COL["jump"], under=False):
        (x1, y1), (x2, y2) = self.xy(a), self.xy(b)
        dash = ' stroke-dasharray="7,5"' if under else ""
        self.el.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="4"{dash}/>')
        for x, y in ((x1, y1), (x2, y2)):
            self.el.append(f'<circle cx="{x}" cy="{y}" r="5" fill="{color}"/>')

    def tp(self, hole, text):
        x, y = self.xy(hole)
        self.el.append(f'<circle cx="{x}" cy="{y}" r="9" fill="none" stroke="#fff" stroke-width="2.5"/>')
        self.el.append(f'<text x="{x}" y="{y - 12}" class="tiny" fill="#fff" text-anchor="middle">{escape(text)}</text>')

    def wire(self, hole, text, color, side="r", lane=0.0):
        """A wire leaving the board to a callout in the margin. lane offsets the run between rows."""
        x, y = self.xy(hole)
        right = side == "r"
        edge = self.x0 + 15.6 * U if right else self.x0 - 4.8 * U
        ex = edge + (40 if right else -40)
        ty = y + lane * U
        used = self._used[side]
        ly = ty
        for _ in range(400):              # bounded: give up nudging after 2000 px
            if not any(abs(ly - u) < 20 for u in used):
                break
            ly += 5
        used.append(ly)
        pts = [(x, y)]
        if lane:
            pts.append((x + (0.5 if right else -0.5) * U, ty))
        pts += [(edge, ty), (ex, ly)]
        self.el.append('<polyline points="' + " ".join(f"{a},{b}" for a, b in pts)
                       + f'" fill="none" stroke="{color}" stroke-width="3.5"/>')
        self.el.append(f'<circle cx="{x}" cy="{y}" r="5" fill="{color}"/>')
        anchor = "start" if right else "end"
        tx = ex + 8 if right else ex - 8
        self.el.append(f'<text x="{tx}" y="{ly + 5}" class="sm" fill="{color}" text-anchor="{anchor}">{escape(text)}</text>')

    def note(self, lines, x=None, y=None):
        x = x if x is not None else self.x0 + 15.6 * U + 400
        y = y if y is not None else self.y0 - 20
        for i, ln in enumerate(lines):
            cls = "noteb" if ln.startswith("## ") else "note"
            self.el.append(f'<text x="{x}" y="{y + i * 21}" class="{cls}">{escape(ln.removeprefix("## "))}</text>')
        self.min_h = max(self.min_h, y + len(lines) * 21 + 20)

    def svg(self):
        h = max(self.y0 + ROWS * U + 110, self.min_h)
        head = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{h}" viewBox="0 0 {self.w} {h}" '
                f'font-family="DejaVu Sans, Arial, sans-serif">'
                '<style>.lab{font-size:13px;fill:#cfd8e6;text-anchor:middle}.sm{font-size:13px}.tiny{font-size:11px}'
                '.note{font-size:14px;fill:#222}.noteb{font-size:14px;fill:#111;font-weight:bold}'
                '.t{font-size:22px;font-weight:bold;fill:#111}.st{font-size:14px;fill:#444}</style>'
                f'<rect width="{self.w}" height="{h}" fill="#fafaf7"/>'
                f'<text x="24" y="36" class="t">{escape(self.title)}</text>'
                f'<text x="24" y="60" class="st">{escape(self.subtitle)}</text>')
        return head + "".join(self.el) + "</svg>"


class Netcheck:
    """Each strip (row + half) or rail carries one net, and no hole is used twice."""

    def __init__(self):
        self.strips, self.holes = {}, {}
        for rail, net in RAILNET.items():
            self.strips[rail] = net

    @staticmethod
    def strip(hole):
        if hole[:2] in RAILX:
            return hole[:2]
        c, r = hole[0], int(hole[1:])
        assert 1 <= r <= ROWS and c in COLX, hole
        return f"{r}{'L' if c in 'ABCDE' else 'R'}"

    def use(self, hole, net, what):
        if hole[:2] not in RAILX:
            if hole in self.holes:
                raise SystemExit(f"hole {hole} used twice: {self.holes[hole]} and {what}")
            self.holes[hole] = what
        s = self.strip(hole)
        if net.startswith("NC"):          # an unconnected pin joins whatever net its strip carries
            return
        if self.strips.get(s, "").startswith("NC"):
            del self.strips[s]
        if self.strips.setdefault(s, net) != net:
            raise SystemExit(f"strip {s} has nets {self.strips[s]} and {net} ({what} at {hole})")


# --- The design -------------------------------------------------------------------------
# Each entry: (hole, net, what). Strip nets come from here; the drawing calls below use
# the same holes, and Netcheck stops the build if two nets meet on one strip.

STEVAL_LEFT = ["VDDIO", "VDD", "OCS", "CSX", "SDX", "OSDO"] + ["NC"] * 6       # pins 1-12, rows 19-30
STEVAL_RIGHT = ["NC", "NC", "SDO/SA0", "SDA", "SCL", "CS", "NC", "NC", "NC", "INT2", "INT1", "GND"]  # pins 24..13
GY_BNO = ["PS0", "PS1", "RST", "INT", "CS", "AD0", "SDA", "SCL", "GND", "VCC"]   # rows 9-18, column I
JST = ["5V", "COM3 RX", "COM3 TX", "PPS", "EXTINT", "GND"]   # simpleRTK3B JST-GH pin 1..6, rows 25-30
# SparkFun GPS-28019 PTH pins wired to A25-A30 (pin names as silkscreened; header/position from
# SparkFun_GNSS_LG580P.kicad_pcb: top 1x9 J6, bottom 1x6 J10). None = row left empty.
LG_HARNESS = [("5V", "top row"), ("RX2", "top row"), ("TX2", "top row"),
              ("PPS", "bottom row"), (None, ""), ("GND", "top row")]
VARIANTS = ("um982", "lg580p")


def sensor_board(variant="um982"):
    if variant not in VARIANTS:
        raise SystemExit(f"unknown variant {variant!r}; use one of {VARIANTS}")
    lg = variant == "lg580p"
    n = Netcheck()
    d = Drawing("Sensor head prototype: ElectroCookie half-size board" + (" (LG580P option)" if lg else ""),
                "Power in, 5 V buck, 3.3 V LDO, BNO085 (UART-RVC) and IIS2ICLX adapter in sockets, "
                + ("SparkFun LG580P wire harness" if lg else "simpleRTK3B pigtail")
                + ", and the 8-wire cable to the CoreS3 SE.")
    d.board()

    # ---- power input (right half, rows 1-8) ----
    n.use("I1", "VIN_RAW", "terminal +"); n.use("I3", "GND", "terminal -")
    d.pin("I1", "", "#2e7d32"); d.pin("I3", "", "#2e7d32")
    x, y = d.xy("I1")
    d.el.append(f'<rect x="{x - 14}" y="{y - 14}" width="28" height="{2 * U + 28}" rx="4" fill="#2e7d32" opacity="0.8" stroke="#fff"/>')
    d.el.append(f'<text x="{x + 20}" y="{y + 30}" class="tiny" fill="#fff">1729128</text>')
    n.use("J3", "GND", "jumper"); n.use("RG3", "GND", "jumper")
    d.jumper("J3", "RG3", COL["gnd"])
    n.use("G1", "VIN_RAW", "SB540 anode"); n.use("G7", "VIN", "SB540 cathode")
    d.part("G1", "G7", "SB540", color="#444")
    x, y = d.xy("G6")
    d.el.append(f'<rect x="{x - 7}" y="{y + 2}" width="14" height="4" fill="#ddd"/>')
    n.use("H7", "VIN", "100uF +"); n.use("H8", "GND", "100uF -")
    d.part("H7", "H8", "100u 35V", color="#203a8a", shape="circle")
    n.use("J8", "GND", "jumper"); n.use("RG8", "GND", "jumper")
    d.jumper("J8", "RG8", COL["gnd"])
    n.use("F7", "VIN", "buck IN+ wire"); n.use("F8", "GND", "buck IN- wire")

    # ---- buck on foam tape over the left half, rows 1-6 ----
    d.outline("A1", "E6", "Mini560 5 V buck", "#333", sub="on foam tape over A1-E6", side="l", row=6)
    # flying leads from the module's pads (pads drawn inside the outline; they aren't holes)
    for pad, tgt, c, lab in (("E3", "F7", COL["vin"], "IN+"), ("E4", "F8", COL["gnd"], "IN-"),
                             ("A3", "L53", COL["5v"], "OUT+"), ("A4", "LG4", COL["gnd"], "OUT-")):
        (x1, y1), (x2, y2) = d.xy(pad), d.xy(tgt)
        x1 += 13 if pad[0] == "A" else -13
        d.el.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{c}" stroke-width="4"/>')
        d.el.append(f'<rect x="{x1 - 7}" y="{y1 - 7}" width="14" height="14" fill="#bbb"/>')
        d.el.append(f'<text x="{x1 + (12 if pad[0] == "A" else -12)}" y="{y1 + 4}" class="tiny" fill="#fff" '
                    f'text-anchor="{"start" if pad[0] == "A" else "end"}">{lab}</text>')
        d.el.append(f'<circle cx="{x2}" cy="{y2}" r="5" fill="{c}"/>')
    n.use("L53", "+5V", "buck OUT+"); n.use("LG4", "GND", "buck OUT-")
    d.part("L57", "LG7", "47u", color="#203a8a", shape="circle")
    d.part("L58", "LG8", "", color="#d08a2a", shape="circle")
    n.use("L57", "+5V", "47uF +"); n.use("LG7", "GND", "47uF -")
    n.use("L58", "+5V", "100nF"); n.use("LG8", "GND", "100nF")

    # ---- BNO085 (GY-BNO08X, 1x10 header) in a 1x10 socket, column I rows 9-18 ----
    # Turned so its body lies over F-H and the channel; pin order top to bottom:
    for i, nm in enumerate(GY_BNO):
        net = {"VCC": "+3V3", "GND": "GND", "PS1": "GND", "PS0": "+3V3", "SDA": "BNO_TX",
               "SCL": "BNO_RXIN"}.get(nm, f"BNO_{nm}")
        n.use(f"I{9 + i}", net, f"BNO {nm}")
    d.outline("E9", "I18", "GY-BNO08X (BNO085)", "#6a1b9a", sub="1x10 socket in I9-I18, chip up", side="r", row=11)
    for i, nm in enumerate(GY_BNO):
        d.pin(f"I{9 + i}", nm, "#4a148c", "l")
    for r, rail, c in ((9, "R3", COL["3v3"]), (10, "RG", COL["gnd"]), (17, "RG", COL["gnd"]), (18, "R3", COL["3v3"])):
        n.use(f"J{r}", RAILNET[rail], "jumper"); n.use(f"{rail}{r}", RAILNET[rail], "jumper")
        d.jumper(f"J{r}", f"{rail}{r}", c)
    n.use("J15", "BNO_TX", "cable wire")
    n.use("J11", "BNO_RST", "test point"); d.tp("J11", "RST")
    n.use("R314", "+3V3", "100nF"); n.use("RG14", "GND", "100nF")
    d.part("R314", "RG14", "", color="#d08a2a", shape="circle")

    # ---- 3.3 V LDO (MCP1700-3302E/TO), left half column C, rows 9-11 ----
    n.use("C9", "GND", "LDO GND"); n.use("C10", "+5V", "LDO VIN"); n.use("C11", "+3V3", "LDO VOUT")
    d.pin("C9", "GND", "#111", "r"); d.pin("C10", "IN", "#111", "r"); d.pin("C11", "OUT", "#111", "r")
    n.use("A9", "GND", "jumper"); n.use("LG9", "GND", "jumper"); d.jumper("A9", "LG9", COL["gnd"])
    n.use("A10", "+5V", "jumper"); n.use("L510", "+5V", "jumper"); d.jumper("A10", "L510", COL["5v"])
    n.use("A11", "+3V3", "3V3 under-board"); n.use("R311", "+3V3", "3V3 under-board")
    d.jumper("A11", "R311", COL["3v3"], under=True)
    n.use("B9", "GND", "1uF in"); n.use("B10", "+5V", "1uF in"); d.part("B9", "B10", "", color="#d08a2a", shape="circle")
    n.use("D9", "GND", "1uF out"); n.use("D11", "+3V3", "1uF out"); d.part("D9", "D11", "1u", color="#d08a2a", shape="circle")

    # ---- power LED, rows 9 and 13 ----
    n.use("L513", "+5V", "LED anode"); n.use("A13", "LED_K", "LED cathode")
    d.part("L513", "A13", "LED", color="#e53935", standing=True, shape="circle")
    n.use("E13", "LED_K", "2k2"); n.use("E9", "GND", "2k2")
    d.part("E13", "E9", "2k2")

    # ---- STEVAL-MKIGIB2V1 DIL24 adapter (IIS2ICLX kit) in a 24-pin 0.6" socket, rows 19-30 ----
    left_net = {"VDDIO": "+3V3", "VDD": "+3V3"}
    right_net = {"SDO/SA0": "GND", "SDA": "I2C_SDA", "SCL": "I2C_SCL", "CS": "+3V3", "GND": "GND",
                 "INT1": "IIS_INT1", "INT2": "IIS_INT2"}
    for i, nm in enumerate(STEVAL_LEFT):
        n.use(f"D{19 + i}", left_net.get(nm, f"NC{i + 1}" if nm == "NC" else f"IIS_{nm}"), f"DIL pin {i + 1} {nm}")
    for i, nm in enumerate(STEVAL_RIGHT):
        pin = 24 - i
        n.use(f"H{19 + i}", right_net.get(nm, f"NC{pin}"), f"DIL pin {pin} {nm}")
    d.outline("D19", "H30", "IIS2ICLX adapter (STEVAL-MKIGIB2V1)", "#37474f", sub="0.6 in DIL24 socket, pin 1 at D19", side="r", row=28)
    for i, nm in enumerate(STEVAL_LEFT):
        d.pin(f"D{19 + i}", (nm if nm != "NC" else "") if i else "1 VDDIO", "#263238", "r")
    for i, nm in enumerate(STEVAL_RIGHT):
        d.pin(f"H{19 + i}", nm.replace("SDO/", "") if nm != "NC" else "", "#263238", "l")
    n.use("A19", "+3V3", "VDDIO-VDD tie"); n.use("A20", "+3V3", "VDDIO-VDD tie"); d.jumper("A19", "A20", COL["3v3"])
    n.use("B19", "+3V3", "3V3 under-board"); n.use("R319", "+3V3", "3V3 under-board")
    d.jumper("B19", "R319", COL["3v3"], under=True)
    n.use("J21", "GND", "SA0 strap"); n.use("RG21", "GND", "SA0 strap"); d.jumper("J21", "RG21", COL["gnd"])
    n.use("J22", "I2C_SDA", "4k7"); n.use("R322", "+3V3", "4k7"); d.part("J22", "R322", "4k7", standing=True)
    n.use("J23", "I2C_SCL", "4k7"); n.use("R323", "+3V3", "4k7"); d.part("J23", "R323", "4k7", standing=True)
    n.use("J24", "+3V3", "CS strap"); n.use("R324", "+3V3", "CS strap"); d.jumper("J24", "R324", COL["3v3"])
    n.use("J30", "GND", "jumper"); n.use("RG30", "GND", "jumper"); d.jumper("J30", "RG30", COL["gnd"])
    n.use("R320", "+3V3", "100nF"); n.use("RG20", "GND", "100nF")
    d.part("R320", "RG20", "", color="#d08a2a", shape="circle")
    n.use("G22", "I2C_SDA", "cable wire"); n.use("G23", "I2C_SCL", "cable wire")
    n.use("I22", "I2C_SDA", "TP"); n.use("I23", "I2C_SCL", "TP")
    d.tp("I22", ""); d.tp("I23", "")

    if lg:
        _lg580p_harness(d, n)
    else:
        # ---- simpleRTK3B JST-GH pigtail on a 1x6 male header, rows 25-30 column A (DIL pins 7-12 are NC) ----
        jnet = {"5V": "+5V", "GND": "GND", "COM3 RX": "UM_RX", "COM3 TX": "UM_TX", "PPS": "UM_PPS", "EXTINT": "UM_EXTINT"}
        for i, nm in enumerate(JST):
            n.use(f"A{25 + i}", jnet[nm], f"JST {nm}")
            d.pin(f"A{25 + i}", "", "#6d4c41")
        n.use("B25", "+5V", "jumper"); n.use("L525", "+5V", "jumper"); d.jumper("B25", "L525", COL["5v"])
        n.use("B30", "GND", "jumper"); n.use("LG30", "GND", "jumper"); d.jumper("B30", "LG30", COL["gnd"])
        n.use("B26", "UM_RX", "cable wire"); n.use("B27", "UM_TX", "cable wire"); n.use("B28", "UM_PPS", "cable wire")
        for h, t in (("E26", "RX"), ("E27", "TX"), ("E28", "PPS")):
            n.use(h, {"RX": "UM_RX", "TX": "UM_TX", "PPS": "UM_PPS"}[t], "TP")
            d.tp(h, t)

    # ---- rail tie and cable ----
    n.use("LG1", "GND", "rail tie"); n.use("RG1", "GND", "rail tie")
    d.jumper("LG1", "RG1", COL["gnd"], under=True)

    # wires leaving the board
    d.wire("I1", "+13.8 V in (terminal +)", COL["vin"], "r", lane=0)
    d.wire("I3", "supply GND (terminal -)", COL["gnd"], "r", lane=0)
    d.wire("G22", "cable 1  wh/or  SDA", COL["i2c"], "r", lane=-0.5)
    d.wire("G23", "cable 3  wh/gn  SCL", COL["i2c"], "r", lane=0.5)
    d.wire("RG26", "cable 2  orange  GND", COL["gnd"], "r")
    if not lg:
        for h, t, c in (("A25", "pigtail 1  5V", COL["5v"]),
                        ("A26", "pigtail 2 COM3 RX + cable 5 wh/bl (B26)", COL["gps"]),
                        ("A27", "pigtail 3 COM3 TX + cable 4 blue (B27)", COL["gps"]),
                        ("A28", "pigtail 4 PPS + cable 8 brown (B28)", COL["gps"]),
                        ("A29", "pigtail 5  EXTINT (not used)", "#999"), ("A30", "pigtail 6  GND", COL["gnd"])):
            d.wire(h, t, c, "l")
        for h in ("B26", "B27", "B28"):
            d.pin(h, "", COL["sig"])
    d.wire("L516", "cable 6  green  +5 V", COL["5v"], "l")
    n.use("L516", "+5V", "cable"); n.use("RG26", "GND", "cable")

    d.note([
        "## Board and rails",
        "ElectroCookie half-size board, rows 1-30. Outer left and outer",
        "right rails = GND; inner left = +5 V; inner right = +3.3 V.",
        "Meter check first: the two inner rails must NOT be joined",
        "(leave the board's power-jumper pads open). Link the two GND",
        "rails with an insulated wire under the board (dashed, row 1).",
        "",
        "## 1. Power in (right half, rows 1-8)",
        "Phoenix 1729128 terminal: + in I1, - in I3. J3 -> GND rail.",
        "SB540 Schottky lying flat G1 (anode) - G7 (band). It's the",
        "reverse-polarity protection: reversed leads, nothing flows.",
        "100 uF 35 V: + H7, - H8. J8 -> GND rail.",
        "Row 7 right = protected 13.8 V; row 8 right = GND.",
        "",
        "## 2. Buck (left half, rows 1-6)",
        "Mini560 5 V on foam tape over A1-E6, wires from its pads:",
        "IN+ <- F7, IN- <- F8, OUT+ -> +5 V rail (slip a ferrite bead",
        "over this wire), OUT- -> GND rail. Check the pad labels on",
        "the module itself. 47 uF + 100 nF across the left rails, row 7-8.",
        "",
        "## 3. BNO085, 1x10 socket in I9-I18",
        "Right-angle header on the GY-BNO08X so it lies flat over F-H,",
        "chip up (upright would make RVC yaw useless). Pins top",
        "to bottom: PS0 I9, PS1, RST, INT, CS, AD0, SDA I15, SCL, GND,",
        "VCC I18. J9 -> +3.3 V (PS0 high), J10 -> GND (PS1 low): that's",
        "UART-RVC. J17 -> GND, J18 -> +3.3 V. VCC gets 3.3 V, which is",
        "safe with or without a regulator on the module. SDA is the",
        "sensor's TX in RVC mode (it needs the module's crystal: fitted).",
        "RST test loop at J11. 100 nF across the right rails at row 14.",
        "",
        "## 4. 3.3 V LDO, left half rows 9-11",
        "MCP1700-3302E/TO in C9 (GND), C10 (VIN), C11 (VOUT), flat",
        "face toward column B. A9 -> GND, A10 -> +5 V; insulated wire",
        "A11 -> +3.3 V rail under the board. 1 uF B9-B10 and D9-D11.",
        "",
        "## 5. Power LED, row 13",
        "LED anode in the +5 V rail, cathode A13; 2.2k flat E13-E9.",
        "",
        "## 6. IIS2ICLX adapter, rows 19-30 (0.6 in socket, D and H)",
        "STEVAL-MKIGIB2V1 pin 1 at D19, pin 24 at H19.",
        "VDDIO/VDD: jumper A19-A20, insulated wire B19 -> +3.3 V rail.",
        "SA0 (H21) -> GND: J21 -> GND rail (address 0x6A).",
        "CS (H24) -> +3.3 V: J24. Pull-ups 4.7k standing J22, J23 to +3.3 V.",
        "100 nF across the right rails at row 20. J30 -> GND rail.",
        "The sensor board itself hangs on ST's flat cable: bolt it",
        "flat, X arrow along the boresight, near the pan axis.",
        "",
    ] + (LG_NOTES if lg else UM_NOTES))
    return d, n


UM_NOTES = [
        "## 7. simpleRTK3B pigtail, A25-A30",
        "JST-GH 6-pin to 0.1 in pigtail into a 1x6 header: pin 1 (5 V)",
        "in A25 ... pin 6 (GND) in A30; cable wires 5, 4, 8 in B26-B28.",
        "These rows share strips with the adapter's unconnected pins",
        "7-12 (ST schematic: no connection). B25 -> +5 V, B30 -> GND.",
        "",
        "## 8. Cable to the CoreS3 SE (Cat6, T568B colors)",
        "1 SDA  2 GND | 3 SCL  6 +5V | 4 COM3 TX  5 COM3 RX | 7 BNO TX  8 PPS",
        "Test loops: J11 RST, E26-E28 RX/TX/PPS, I22/I23 SDA/SCL.",
]

LG_NOTES = [
        "## 7. SparkFun LG580P harness, A25-A30",
        "The SparkFun board sits beside this one on 4-40 standoffs.",
        "Solder 5 short wires (or a 1x6 header + Dupont leads) from",
        "its PTH pins: 5V -> A25, RX2 -> A26, TX2 -> A27,",
        "PPS -> A28, GND -> A30 (A29 empty). 5V, GND, TX2, RX2 are on",
        "the top 1x9 row (GND 5V 3V3 TX2 RX2 ...); PPS is on the",
        "bottom row (GND 3V3 SDA SCL SRDY RTK PPS RST 3V3_EN EVENT).",
        "Leave its 3V3 pins alone: they're its own LDO's OUTPUT.",
        "Cable wires 5, 4, 8 in B26-B28. B25 -> +5 V, B30 -> GND.",
        "These rows share strips with the adapter's NC pins 7-12.",
        "",
        "## 8. Cable to the CoreS3 SE (Cat6, T568B colors)",
        "1 SDA  2 GND | 3 SCL  6 +5V | 4 GNSS TX  5 GNSS RX | 7 BNO TX  8 PPS",
        "Same pins as the UM982 option: TX2 -> G18, RX2 <- G17, PPS -> G10.",
        "Test loops: J11 RST, E26-E28 RX/TX/PPS, I22/I23 SDA/SCL.",
]


def _lg580p_harness(d, n):
    """GNSS hookup for the SparkFun GPS-28019: wires from its PTH pins into A25-A30."""
    net = {"5V": "+5V", "GND": "GND", "RX2": "LG_RX", "TX2": "LG_TX", "PPS": "LG_PPS"}
    col = {"5V": COL["5v"], "GND": COL["gnd"]}
    cable = {"RX2": " + cable 5 wh/bl (B26)", "TX2": " + cable 4 blue (B27)", "PPS": " + cable 8 brown (B28)"}
    for i, (pin, where) in enumerate(LG_HARNESS):
        h = f"A{25 + i}"
        if pin is None:
            continue
        n.use(h, net[pin], f"LG580P {pin}")
        d.pin(h, "", "#6d4c41")
        d.wire(h, f"SparkFun {pin} ({where}){cable.get(pin, '')}", col.get(pin, COL["gps"]), "l")
    n.use("B25", "+5V", "jumper"); n.use("L525", "+5V", "jumper"); d.jumper("B25", "L525", COL["5v"])
    n.use("B30", "GND", "jumper"); n.use("LG30", "GND", "jumper"); d.jumper("B30", "LG30", COL["gnd"])
    n.use("B26", "LG_RX", "cable wire"); n.use("B27", "LG_TX", "cable wire"); n.use("B28", "LG_PPS", "cable wire")
    for h, t in (("E26", "RX"), ("E27", "TX"), ("E28", "PPS")):
        n.use(h, {"RX": "LG_RX", "TX": "LG_TX", "PPS": "LG_PPS"}[t], "TP")
        d.tp(h, t)


def main(out, variant="um982"):
    d, n = sensor_board(variant)
    os.makedirs(out, exist_ok=True)
    stem = "proto-sensor-board" + ("" if variant == "um982" else f"-{variant}")
    with open(os.path.join(out, stem + ".svg"), "w") as f:
        f.write(d.svg())
    nets = {}
    for s, net in n.strips.items():
        nets.setdefault(net, []).append(s)
    with open(os.path.join(out, stem + "-nets.txt"), "w") as f:
        f.write("# Net -> strips (row+L/R half, or rail). Generated by make_proto.py; do not edit.\n")
        for net in sorted(nets):
            f.write(f"{net}: {' '.join(sorted(nets[net], key=lambda s: (len(s), s)))}\n")
    print("ok:", len(n.holes), "holes,", len(nets), "nets")


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("out", nargs="?", default=os.path.dirname(os.path.abspath(__file__)))
    ap.add_argument("--variant", choices=VARIANTS, default="um982")
    a = ap.parse_args()
    main(a.out, a.variant)
