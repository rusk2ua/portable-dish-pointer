"""Route the sensor-head board with a simple grid maze router, then pour GND and stitch it.

There's no Java on the build Mac, so Freerouting isn't used. This is a plain
two-layer A* router on a 0.25 mm grid: each net is routed as a tree, joining
its nearest unconnected pad each time, with every copper object inflated by
the clearance plus half the width of the track being routed. kicad-cli's DRC
then checks the result (build.sh); this router's geometry is conservative but
DRC is the judge.

usage: route.py board.kicad_pcb [seed]
Writes the routed, filled board in place. Run with KiCad's bundled Python.
"""
import heapq
import math
import random
import sys

import pcbnew

PATH = sys.argv[1]
SEED = int(sys.argv[2]) if len(sys.argv) > 2 else 1
OX, OY = 100.0, 50.0
GRID = 0.25
CLEAR = 0.2          # copper clearance used by the router (DRC minimum is 0.2)
MARGIN = 0.06        # extra, for the grid's diagonal steps
EDGE = 0.5           # copper to board edge
VIA_D, VIA_DRILL = 0.7, 0.35
VIA_COST = 12.0
WIDTH = {"VIN_RAW": 0.8, "VIN": 0.8, "+5V_BUCK": 0.8, "+5V": 0.8, "GND": 0.5, "+3V3": 0.5}
SIG_W = 0.25
ORDER_FIRST = ["VIN_RAW", "VIN", "+5V_BUCK", "+5V", "+3V3"]
LAYERS = (pcbnew.F_Cu, pcbnew.B_Cu)
# layer direction preference: top runs mostly horizontal, bottom mostly vertical
PREF = ({"h": 1.0, "v": 1.35, "d": 1.25}, {"h": 1.35, "v": 1.0, "d": 1.25})

board = pcbnew.LoadBoard(PATH)
for t in list(board.GetTracks()):
    board.Remove(t)

bb = board.GetBoardEdgesBoundingBox()
BW = pcbnew.ToMM(bb.GetWidth())
BH = pcbnew.ToMM(bb.GetHeight())
NX, NY = int(BW / GRID) + 1, int(BH / GRID) + 1
N = NX * NY
CLASSES = sorted(set(list(WIDTH.values()) + [SIG_W, VIA_D]))


def to_mm(v):
    return pcbnew.ToMM(v.x) - OX, pcbnew.ToMM(v.y) - OY


def width_of(net):
    return WIDTH.get(net, SIG_W)


# ------------------------------------------------------------------ geometry: distance to copper
def d_seg(px, py, ax, ay, bx, by):
    dx, dy = bx - ax, by - ay
    L = dx * dx + dy * dy
    t = 0.0 if L == 0 else max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / L))
    return math.hypot(px - ax - t * dx, py - ay - t * dy)


def pad_shape(pad, layer):
    """A distance function (mm) for the pad's copper on one layer, and its bounding radius."""
    cx, cy = to_mm(pad.GetPosition())
    sz = pad.GetSize(layer)
    sx, sy = pcbnew.ToMM(sz.x) / 2, pcbnew.ToMM(sz.y) / 2
    ang = math.radians(pad.GetOrientation().AsDegrees())
    ca, sa = math.cos(ang), math.sin(ang)
    shape = pad.GetShape(layer)
    if shape == pcbnew.PAD_SHAPE_CUSTOM:      # e.g. solder-jumper pads: use the bounding box
        r = pad.GetBoundingBox()
        sx, sy = pcbnew.ToMM(r.GetWidth()) / 2, pcbnew.ToMM(r.GetHeight()) / 2
        cx, cy = to_mm(r.GetCenter())
        ca, sa = 1.0, 0.0

    def local(px, py):
        dx, dy = px - cx, py - cy
        return dx * ca - dy * sa, dx * sa + dy * ca

    if shape == pcbnew.PAD_SHAPE_CIRCLE:
        r = sx

        def f(px, py):
            return math.hypot(px - cx, py - cy) - r
    elif shape == pcbnew.PAD_SHAPE_OVAL:
        if sx >= sy:
            a, r = sx - sy, sy

            def f(px, py):
                u, v = local(px, py)
                return d_seg(u, v, -a, 0, a, 0) - r
        else:
            a, r = sy - sx, sx

            def f(px, py):
                u, v = local(px, py)
                return d_seg(u, v, 0, -a, 0, a) - r
    else:                       # rect, roundrect, anything else: its rectangle
        def f(px, py):
            u, v = local(px, py)
            qx, qy = abs(u) - sx, abs(v) - sy
            return math.hypot(max(qx, 0), max(qy, 0)) + min(max(qx, qy), 0)
    return f, (cx, cy), math.hypot(sx, sy)


# ------------------------------------------------------------------ maps
net_ids = {}


def nid(name):
    if name not in net_ids:
        net_ids[name] = len(net_ids) + 1
    return net_ids[name]


owner = {(w, l): bytearray(N) for w in CLASSES for l in range(2)}
core = [bytearray(N), bytearray(N)]
BLOCK = 255


def cells_near(cx, cy, r):
    i0, i1 = max(0, int((cx - r) / GRID)), min(NX - 1, int((cx + r) / GRID) + 1)
    j0, j1 = max(0, int((cy - r) / GRID)), min(NY - 1, int((cy + r) / GRID) + 1)
    for j in range(j0, j1 + 1):
        for i in range(i0, i1 + 1):
            yield i, j, j * NX + i


def claim(dist, cx, cy, rad, layer, k, extra_clear=0.0):
    """Mark cells near a copper object of net k (k=BLOCK: an obstacle for everyone)."""
    reach = rad + CLEAR + extra_clear + max(CLASSES) / 2 + MARGIN
    for i, j, idx in cells_near(cx, cy, reach):
        d = dist(i * GRID, j * GRID)
        for w in CLASSES:
            if d < CLEAR + extra_clear + w / 2 + MARGIN:
                m = owner[(w, layer)]
                o = m[idx]
                if o == 0:
                    m[idx] = k
                elif o != k:
                    m[idx] = BLOCK


# board edge
for w in CLASSES:
    lim = EDGE + w / 2
    for l in range(2):
        m = owner[(w, l)]
        for j in range(NY):
            for i in range(NX):
                x, y = i * GRID, j * GRID
                if x < lim or y < lim or x > BW - lim or y > BH - lim:
                    m[j * NX + i] = BLOCK

# rule areas (copper keep-outs): circles
for z in board.Zones():
    if not z.GetIsRuleArea():
        continue
    ol = z.Outline()
    pts = [to_mm(ol.CVertex(k)) for k in range(ol.TotalVertices())]
    cx = sum(p[0] for p in pts) / len(pts)
    cy = sum(p[1] for p in pts) / len(pts)
    r = max(math.hypot(p[0] - cx, p[1] - cy) for p in pts)
    for l in range(2):
        claim(lambda px, py, cx=cx, cy=cy, r=r: math.hypot(px - cx, py - cy) - r, cx, cy, r, l, BLOCK,
              extra_clear=-CLEAR)

pads_by_net = {}
for fp in board.GetFootprints():
    for pad in fp.Pads():
        net = pad.GetNetname()
        on = [l for l, L in enumerate(LAYERS) if pad.IsOnLayer(L)]
        if pad.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH:
            cx, cy = to_mm(pad.GetPosition())
            r = pcbnew.ToMM(pad.GetDrillSize().x) / 2
            for l in range(2):
                claim(lambda px, py, cx=cx, cy=cy, r=r: math.hypot(px - cx, py - cy) - r, cx, cy, r, l, BLOCK)
            continue
        k = nid(net) if net and not net.startswith("unconnected-") else BLOCK
        cells = []
        for l in on:
            f, (cx, cy), rad = pad_shape(pad, LAYERS[l])
            claim(f, cx, cy, rad, l, k)
            if k != BLOCK:
                for i, j, idx in cells_near(cx, cy, rad):
                    if f(i * GRID, j * GRID) <= -0.05:
                        core[l][idx] = k
                        cells.append((l, idx))
        if k != BLOCK:
            pads_by_net.setdefault(net, []).append(dict(ref=fp.GetReference(), num=pad.GetNumber(),
                                                        pos=to_mm(pad.GetPosition()), cells=cells))


# ------------------------------------------------------------------ A*
DIRS = [(1, 0, 1.0, "h"), (-1, 0, 1.0, "h"), (0, 1, 1.0, "v"), (0, -1, 1.0, "v"),
        (1, 1, 1.4142, "d"), (1, -1, 1.4142, "d"), (-1, 1, 1.4142, "d"), (-1, -1, 1.4142, "d")]


def passable(w, l, idx, k):
    if core[l][idx] == k:
        return True
    o = owner[(w, l)][idx]
    return o == 0 or o == k


def astar(sources, targets, goal, k, w):
    gx, gy = goal[0] / GRID, goal[1] / GRID
    tset = set(targets)
    openq = []
    best = {}
    prev = {}
    for s in sources:
        best[s] = 0.0
        l, idx = s
        i, j = idx % NX, idx // NX
        heapq.heappush(openq, (math.hypot(i - gx, j - gy) * 0.95, 0.0, s))
    while openq:
        f, g, s = heapq.heappop(openq)
        if g > best.get(s, 1e18):
            continue
        if s in tset:
            path = [s]
            while s in prev:
                s = prev[s]
                path.append(s)
            return path[::-1]
        l, idx = s
        i, j = idx % NX, idx // NX
        pref = PREF[l]
        for di, dj, c, kind in DIRS:
            ni, nj = i + di, j + dj
            if not (0 <= ni < NX and 0 <= nj < NY):
                continue
            nidx = nj * NX + ni
            if not passable(w, l, nidx, k):
                continue
            if kind == "d":       # no corner cutting
                if not (passable(w, l, j * NX + ni, k) or passable(w, l, nj * NX + i, k)):
                    continue
            ng = g + c * pref[kind]
            ns = (l, nidx)
            if ng < best.get(ns, 1e18):
                best[ns] = ng
                prev[ns] = s
                heapq.heappush(openq, (ng + math.hypot(ni - gx, nj - gy) * 0.95, ng, ns))
        # via
        ol = 1 - l
        # vias: never inside a pad (the owner maps, not the pad cores, decide)
        if owner[(VIA_D, l)][idx] in (0, k) and owner[(VIA_D, ol)][idx] in (0, k) \
                and not core[0][idx] and not core[1][idx] and passable(w, ol, idx, k):
            ns = (ol, idx)
            ng = g + VIA_COST
            if ng < best.get(ns, 1e18):
                best[ns] = ng
                prev[ns] = s
                heapq.heappush(openq, (ng + math.hypot(i - gx, j - gy) * 0.95, ng, ns))
    return None


def commit(path, k, w):
    """Turn a cell path into tracks and vias, claim their cells, and return the items."""
    items = []
    run = [path[0]]

    def flush(run):
        l = run[0][0]
        pts = [(s[1] % NX * GRID, s[1] // NX * GRID) for s in run]
        # merge collinear points
        out = [pts[0]]
        for a, b2 in zip(pts[1:], pts[2:] + [None]):
            if b2 is None:
                out.append(a)
                break
            p = out[-1]
            if abs((a[0] - p[0]) * (b2[1] - a[1]) - (a[1] - p[1]) * (b2[0] - a[0])) > 1e-9:
                out.append(a)
        for a, b2 in zip(out, out[1:]):
            items.append(("track", l, a, b2, w))
            claim(lambda px, py, a=a, b2=b2: d_seg(px, py, a[0], a[1], b2[0], b2[1]) - w / 2,
                  (a[0] + b2[0]) / 2, (a[1] + b2[1]) / 2, math.hypot(b2[0] - a[0], b2[1] - a[1]) / 2 + w / 2,
                  l, k)

    for s in path[1:]:
        if s[0] != run[-1][0]:
            if len(run) > 1:
                flush(run)
            x, y = s[1] % NX * GRID, s[1] // NX * GRID
            items.append(("via", x, y))
            for l in range(2):
                claim(lambda px, py, x=x, y=y: math.hypot(px - x, py - y) - VIA_D / 2, x, y, VIA_D / 2, l, k)
            run = [s]
        else:
            run.append(s)
    if len(run) > 1:
        flush(run)
    return items


def route_net(net):
    k, w = nid(net), width_of(net)
    pads = pads_by_net[net]
    if len(pads) < 2:
        return [], 0
    # start from the pad nearest the net's centroid's far end: just the first pad
    left = list(range(1, len(pads)))
    tree = set(pads[0]["cells"])
    items, fails = [], 0
    while left:
        # nearest unconnected pad to the tree's pads
        tp = [pads[0]["pos"]] + [it[2] for it in items if it[0] == "track"]
        left.sort(key=lambda q: min(math.hypot(pads[q]["pos"][0] - a[0], pads[q]["pos"][1] - a[1]) for a in tp))
        q = left.pop(0)
        path = astar(list(tree), pads[q]["cells"], pads[q]["pos"], k, w)
        if path is None:
            fails += 1
            print(f"   FAIL {net}: {pads[q]['ref']}.{pads[q]['num']}")
            continue
        items += commit(path, k, w)
        tree.update(path)
        tree.update(pads[q]["cells"])
    return items, fails


nets = sorted(pads_by_net, key=lambda n: (ORDER_FIRST.index(n) if n in ORDER_FIRST else
                                         (99 if n == "GND" else 50), n))
rnd = random.Random(SEED)
if SEED > 1:                       # later tries: shuffle the signal nets
    mid = [n for n in nets if n not in ORDER_FIRST and n != "GND"]
    rnd.shuffle(mid)
    nets = [n for n in nets if n in ORDER_FIRST] + mid + ["GND"]
all_items, total_fail = [], 0
for net in nets:
    items, fails = route_net(net)
    total_fail += fails
    all_items += [(net,) + it for it in items]
    print(f"{net:10s} {sum(1 for i in items if i[0] == 'track'):4d} tracks {sum(1 for i in items if i[0] == 'via'):3d} vias"
          + (f"  {fails} FAILED" if fails else ""))

nets_by_name = board.GetNetsByName()
for it in all_items:
    ni = nets_by_name[it[0]]
    if it[1] == "track":
        _, _, l, a, b2, w = it
        t = pcbnew.PCB_TRACK(board)
        t.SetStart(pcbnew.VECTOR2I(pcbnew.FromMM(a[0] + OX), pcbnew.FromMM(a[1] + OY)))
        t.SetEnd(pcbnew.VECTOR2I(pcbnew.FromMM(b2[0] + OX), pcbnew.FromMM(b2[1] + OY)))
        t.SetWidth(pcbnew.FromMM(w))
        t.SetLayer(LAYERS[l])
        t.SetNet(ni)
        board.Add(t)
    else:
        _, _, x, y = it
        v = pcbnew.PCB_VIA(board)
        v.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(x + OX), pcbnew.FromMM(y + OY)))
        v.SetWidth(pcbnew.FromMM(VIA_D))
        v.SetDrill(pcbnew.FromMM(VIA_DRILL))
        v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
        v.SetNet(ni)
        board.Add(v)

# ------------------------------------------------------------------ GND pour and stitching vias
filler = pcbnew.ZONE_FILLER(board)
zones = [z for z in board.Zones() if not z.GetIsRuleArea()]
filler.Fill(zones)
gnd = nets_by_name["GND"]
n_stitch = 0
STEP = 8.0
for zf in zones[:1]:
    pass
fz = {z.GetLayer(): z for z in zones}
y = 3.0
while y < BH - 2:
    x = 3.0
    while x < BW - 2:
        i, j = int(round(x / GRID)), int(round(y / GRID))
        idx = j * NX + i
        ok = all(owner[(VIA_D, l)][idx] in (0, nid("GND")) for l in range(2))
        if ok:
            p = pcbnew.VECTOR2I(pcbnew.FromMM(i * GRID + OX), pcbnew.FromMM(j * GRID + OY))
            inside = all(fz[L].GetFilledPolysList(L).Contains(p) and
                         all(fz[L].GetFilledPolysList(L).Contains(
                             pcbnew.VECTOR2I(p.x + pcbnew.FromMM(1.0 * math.cos(a)), p.y + pcbnew.FromMM(1.0 * math.sin(a))))
                             for a in (0, 1.57, 3.14, 4.71))
                         for L in LAYERS)
            if inside:
                v = pcbnew.PCB_VIA(board)
                v.SetPosition(p)
                v.SetWidth(pcbnew.FromMM(VIA_D))
                v.SetDrill(pcbnew.FromMM(VIA_DRILL))
                v.SetLayerPair(pcbnew.F_Cu, pcbnew.B_Cu)
                v.SetNet(gnd)
                board.Add(v)
                n_stitch += 1
        x += STEP
    y += STEP
filler.Fill(zones)
board.Save(PATH)
print(f"routed: {sum(1 for i in all_items if i[1] == 'track')} tracks, {sum(1 for i in all_items if i[1] == 'via')} vias, "
      f"{n_stitch} GND stitching vias; failed connections: {total_fail}")
