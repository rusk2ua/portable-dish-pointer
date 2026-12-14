"""Write hardware/pcb-lg580p/sensor-head-lg580p.kicad_sch from design.py.

Symbols come from KiCad's standard libraries (copied into the file's
lib_symbols, as eeschema does). Each connected pin gets a short wire and a
global label (or a power symbol for +5V, +3V3, GND); each unused pin gets a
no-connect flag. The file is written in KiCad 9 format; build.sh then runs
`kicad-cli sch upgrade` so it's saved as KiCad 10.

usage: make_sch.py <out.kicad_sch> <symbol library dir>
"""
import math
import sys
import uuid as _uuid

import design as D
from sexpr import Q, dump, find, first, parse

OUT, SYMDIR = sys.argv[1], sys.argv[2]
PROJECT = "sensor-head-lg580p"
NS = _uuid.UUID("6b0b4e8e-2f0e-4d65-9a55-5a1f0e1d0a01")   # fixed namespace: stable UUIDs across rebuilds
ROOT = str(_uuid.uuid5(NS, "root"))
STUB = 5.08


def uid(*key):
    return str(_uuid.uuid5(NS, "/".join(str(k) for k in key)))


# ------------------------------------------------------------------ library symbols
_libs = {}


def lib_symbol(lib_id):
    """The library symbol, flattened if it extends another, named lib:name."""
    lib, name = lib_id.split(":")
    if lib not in _libs:
        tree = parse(open(f"{SYMDIR}/{lib}.kicad_sym").read())
        _libs[lib] = {s[1]: s for s in find(tree, "symbol")}
    syms = _libs[lib]
    s = syms[name]
    ext = first(s, "extends")
    if ext:
        parent = syms[ext[1]]
        props = find(s, "property")
        body = [n for n in parent[2:] if not (isinstance(n, list) and n[0] == "property")]
        out = ["symbol", Q(name)]
        # keep the parent's flags (pin_names etc.) ahead of the properties, its units after
        head = [n for n in body if isinstance(n, list) and n[0] != "symbol" and n[0] != "embedded_fonts"]
        units = [n for n in body if isinstance(n, list) and n[0] == "symbol"]
        tail = [n for n in body if isinstance(n, list) and n[0] == "embedded_fonts"]
        out += head + props
        for u in units:
            u = list(u)
            u[1] = Q(u[1].replace(ext[1], name, 1))
            out.append(u)
        out += tail
        s = out
    s = list(s)
    s[1] = Q(lib_id)
    return s


def pins_of(sym):
    """pin number -> (x, y, angle) in symbol coordinates (y up)."""
    out = {}

    def walk(n):
        for c in n:
            if isinstance(c, list):
                if c[0] == "pin":
                    at = first(c, "at")
                    out[first(c, "number")[1]] = (float(at[1]), float(at[2]), float(at[3]))
                else:
                    walk(c)
    walk(sym)
    return out


def prop_positions(sym):
    return {p[1]: (float(first(p, "at")[1]), float(first(p, "at")[2])) for p in find(sym, "property")}


# ------------------------------------------------------------------ geometry
def rot(x, y, r):
    """Rotate a y-down vector by r degrees, counterclockwise as seen on the sheet."""
    for _ in range(int(r // 90) % 4):
        x, y = y, -x
    return x, y


def snap(v):
    return round(v / 1.27) * 1.27


def fmt(v):
    v = round(v, 4)
    return str(int(v)) if v == int(v) else f"{v:g}"


def font(size=1.27, justify=None, hide=False):
    e = ["effects", ["font", ["size", fmt(size), fmt(size)]]]
    if justify:
        e.append(["justify"] + justify)
    if hide:
        e.append(["hide", "yes"])
    return e


# ------------------------------------------------------------------ build
items = []
lib_used = {}


def wire(a, b, key):
    items.append(["wire", ["pts", ["xy", fmt(a[0]), fmt(a[1])], ["xy", fmt(b[0]), fmt(b[1])]],
                  ["stroke", ["width", "0"], ["type", "default"]], ["uuid", Q(uid("w", *key))]])


def dir_angle(dx, dy):
    if abs(dx) > abs(dy):
        return 0 if dx > 0 else 180
    return 270 if dy > 0 else 90


def glabel(net, at, ang, key):
    just = {0: ["left"], 180: ["right"], 90: ["left"], 270: ["right"]}[ang]
    items.append(["global_label", Q(net), ["shape", "passive"], ["at", fmt(at[0]), fmt(at[1]), str(ang)],
                  ["fields_autoplaced", "yes"], font(justify=just), ["uuid", Q(uid("gl", *key))],
                  ["property", Q("Intersheetrefs"), Q("${INTERSHEET_REFS}"), ["at", fmt(at[0]), fmt(at[1]), "0"],
                   font(justify=just, hide=True)]])


n_pwr = [0]


def power_symbol(net, at, ang):
    """A power symbol whose graphic points along ang (the stub's outward direction)."""
    lib_id = {"+5V": "power:+5V", "+3V3": "power:+3V3", "GND": "power:GND"}[net]
    if net == "GND":
        r = {270: 0, 0: 90, 90: 180, 180: 270}[ang]
    else:
        r = {90: 0, 180: 90, 270: 180, 0: 270}[ang]
    n_pwr[0] += 1
    place(f"#PWR{n_pwr[0]:02d}", lib_id, net, "", {"1": None}, at, r, power=True)


def place(ref, lib_id, value, footprint, pins, at, r, fields=None, dnp=False, power=False, in_bom=True):
    sym = lib_symbol(lib_id)
    lib_used[lib_id] = sym
    pp = pins_of(sym)
    props = prop_positions(sym)
    x0, y0 = at
    node = ["symbol", ["lib_id", Q(lib_id)], ["at", fmt(x0), fmt(y0), str(r)], ["unit", "1"],
            ["exclude_from_sim", "no"], ["in_bom", "yes" if in_bom and not power else "no"],
            ["on_board", "no" if power else "yes"], ["dnp", "yes" if dnp else "no"],
            ["uuid", Q(uid("sym", ref))]]

    def prop(name, val, hide=False):
        px, py = props.get(name, (0.0, 0.0))
        dx, dy = rot(px, -py, r)
        node.append(["property", Q(name), Q(val), ["at", fmt(snap(x0 + dx) if not hide else x0),
                                                   fmt(snap(y0 + dy) if not hide else y0), "0"],
                     font(hide=hide)])
    prop("Reference", ref, hide=power)
    prop("Value", value)
    prop("Footprint", footprint, hide=True)
    prop("Datasheet", "", hide=True)
    for k, v in (fields or {}).items():
        prop(k, v, hide=True)
    for num in sorted(pp, key=lambda s: (len(s), s)):
        node.append(["pin", Q(num), ["uuid", Q(uid("pin", ref, num))]])
    node.append(["instances", ["project", Q(PROJECT),
                               ["path", Q("/" + ROOT), ["reference", Q(ref)], ["unit", "1"]]]])
    items.append(node)
    if power:
        return
    # wires, labels and no-connect flags at the pins
    for num, (px, py, pa) in pp.items():
        ex, ey = rot(px, -py, r)
        ex, ey = x0 + ex, y0 + ey
        net = pins.get(num, None)
        if num not in pins and not pins:
            continue
        if net is None:
            items.append(["no_connect", ["at", fmt(ex), fmt(ey)], ["uuid", Q(uid("nc", ref, num))]])
            continue
        # outward = away from the body: opposite the pin's own direction
        ox, oy = -math.cos(math.radians(pa)), math.sin(math.radians(pa))
        ox, oy = rot(round(ox), round(oy), r)
        end = (ex + ox * STUB, ey + oy * STUB)
        wire((ex, ey), end, (ref, num))
        ang = dir_angle(ox, oy)
        if net in D.POWER_NETS:
            power_symbol(net, end, ang)
        else:
            glabel(net, end, ang, (ref, num))


for p in D.PARTS:
    f = dict(p["fields"])
    dnp = bool(f.pop("dnp", False))
    in_bom = not p["ref"].startswith(("H", "JP"))
    place(p["ref"], p["symbol"], p["value"], p["footprint"], p["pins"], p["at"], p["rot"], f,
          dnp=dnp, in_bom=in_bom)

for i, (net, at) in enumerate(D.PWR_FLAGS):
    place(f"#FLG{i + 1:02d}", "power:PWR_FLAG", "PWR_FLAG", "", {"1": None}, at, 0, power=True)
    end = (at[0], at[1] + STUB)
    wire(at, end, ("flg", i))
    power_symbol(net, end, 270)

for i, (at, text) in enumerate(D.NOTES):
    items.append(["text", Q(text), ["exclude_from_sim", "no"], ["at", fmt(at[0]), fmt(at[1]), "0"],
                  font(justify=["left", "bottom"]), ["uuid", Q(uid("note", i))]])

sch = ["kicad_sch", ["version", "20250114"], ["generator", Q("eeschema")], ["generator_version", Q("9.0")],
       ["uuid", Q(ROOT)], ["paper", Q("A3")],
       ["title_block", ["title", Q(D.TITLE)], ["date", Q(D.DATE)], ["rev", Q(D.REV)],
        ["company", Q("Copyright (c) 2026 Rus Healy, K2UA. MIT license.")],
        ["comment", "1", Q("github.com/rusk2ua/portable-dish-pointer  hardware/pcb-lg580p")],
        ["comment", "2", Q("Generated by gen/make_sch.py from gen/design.py")]],
       ["lib_symbols"] + [lib_used[k] for k in sorted(lib_used)]]
sch += items
sch += [["sheet_instances", ["path", Q("/"), ["page", Q("1")]]], ["embedded_fonts", "no"]]
open(OUT, "w").write(dump(sch) + "\n")
print(f"wrote {OUT}: {len(D.PARTS)} parts, {n_pwr[0]} power symbols")
