# Sensor-head PCB, LG580P option, Rev A

The same board as [`../pcb/`](../pcb/README.md), but for the **SparkFun GPS-28019** (Quectel LG580P quad-band heading breakout) instead of the ArduSimple simpleRTK3B Compass (UM982). The SparkFun board plugs into two female header rows (J5, J6) and sits on four 11 mm standoffs (H5–H8). Everything else (power in, buck, LDO, BNO085 and IIS2ICLX sockets, JP1, pull-ups, the RJ45 pinout, the I2C expansion pads) is unchanged from the UM982 board. The spec it was built from is [`SPEC.md`](SPEC.md); the matching hand-wired prototype is [`../prototype-lg580p/`](../prototype-lg580p/README.md). The UM982 board in `../pcb/` is untouched and stays the primary option.

| | |
|---|---|
| Size | 100 × 90 mm, 2 layers, 1.6 mm FR-4, 1 oz, HASL (same outline and corner holes as the UM982 board) |
| Parts | 46 footprints, all through-hole except the SA0 solder jumper (copper only) |
| Routing | 403 tracks, 20 signal vias, GND pour on both layers with 63 stitching vias |
| Tracks and rules | Same as the UM982 board: 0.25 mm signals, 0.5 mm +3V3/GND, 0.8 mm power; JLCPCB 2-layer rules |
| Checks | ERC 0 errors 0 warnings; DRC 0 violations (errors and warnings), 0 unconnected pads, 0 schematic-parity issues |

![Top](img/sensor-head-lg580p-top.png)

![Bottom](img/sensor-head-lg580p-bottom.png)

## Files

| File | What it is |
|---|---|
| `sensor-head-lg580p.kicad_pro`, `.kicad_sch`, `.kicad_pcb` | The KiCad 10 project. Open the `.kicad_pro`. |
| `sensor-head-lg580p.pretty/` | The Mini560 flying-lead footprint (a copy of the UM982 board's) |
| `fab/sensor-head-lg580p-revA-gerbers.zip` | Gerbers and Excellon drill for JLCPCB |
| `fab/sensor-head-lg580p-revA-print-letter.pdf` | Full-size print on US Letter with a 100 mm scale bar |
| `sensor-head-lg580p-revA-schematic.pdf` | The schematic |
| `sensor-head-lg580p-bom.csv` | Parts list, plus what isn't on the board (SparkFun board, its male headers, standoffs) |
| `reports/` | ERC and DRC reports, and the netlist the board was built from |
| `gen/`, `build.sh` | The generator scripts, copied from `../pcb/gen/` and changed for this option |

## How the board is made

Exactly as for the UM982 board (see [its README](../pcb/README.md#how-the-board-is-made)): `gen/design.py` is the circuit as a table, `gen/make_sch.py` writes the schematic, `kicad-cli` runs ERC and exports the netlist, `gen/make_pcb.py` builds the board from that netlist, `gen/route.py` routes it, DRC checks it with schematic parity, and `gen/fab.py` writes the outputs. The two generators are separate copies, so a change to one doesn't reach the other.

```
cd ~/dev/Claude/portable-dish-pointer/hardware/pcb-lg580p
./build.sh
```

## What's different from the UM982 board

- **A1 (Uno shield) and J2 (JST-GH pigtail header) are gone.** J5 (1 × 9) and J6 (1 × 10) female sockets take the SparkFun board directly, so no pigtail is needed: UART2, PPS and power all come through the headers.
- **J5:** pin 1 GND, 2 5V → +5V, 4 TX2 → LG_TX, 5 RX2 → LG_RX; 3V3, CS, PICO, POCI, SCK unconnected.
- **J6:** pin 1 GND, 7 PPS → LG_PPS, 8 RST → LG_RST; 3V3, SDA, SCL, SRDY, RTK, 3V3_EN, EVENT unconnected. The 3V3 pins are the SparkFun board's own LDO output, and SDA/SCL stay off the IIS2ICLX bus (SPEC.md explains why).
- **Nets renamed** UM_TX/UM_RX/UM_PPS → LG_TX/LG_RX/LG_PPS. J3 pins are unchanged: 4 LG_TX, 5 LG_RX, 8 LG_PPS.
- **TP13 (LG_RST)** added to the test-loop row, for a bench reset with a clip lead. The row is now at 4.6 mm pitch instead of 5 mm.
- **A PWR_FLAG on +5V.** On the UM982 board the Uno symbol's 5V pin satisfied ERC; J5 is a plain connector, so +5V needed a flag.
- **Under the SparkFun outline,** between its two header rows: C3, C4, C5, U2 (TO-92), R2, R3. Nothing there is taller than the TO-92 (about 5 mm), well under the ~8 mm that 11 mm standoffs leave.

## Layout

- **SparkFun board, upper right.** Its antenna edge is on the right, and the two SMA jacks end flush with the right board edge (the outline is placed 7.5 mm in from it), so coax leaves straight off the edge. The F.Silk outline (50.8 × 43.2 mm), the two SMA bodies and the label "SparkFun GPS-28019 (LG580P), antenna edge ->" are printed. Every pin of J5/J6 is labeled with its SparkFun name.
- **H5–H8** are at the SparkFun standoff positions (a 45.72 × 38.1 mm rectangle), each with a 7.6 mm copper keep-out on both sides, like H1–H4.
- **USB-C clearance:** the USB-C position on the SparkFun board's left edge is marked, and the 25 × 15 mm zone to its left has no part taller than ~8 mm (only the low FB1 lead and tracks), so a USB cable can plug in for configuration while the board is mounted.
- **Everything else** is where it is on the UM982 board: power in and the Mini560 area on the left, J1 and J3 on the left edge, U4 along the bottom middle, U3 at the bottom right, J4 and R4/R5 at the bottom left, test loops along the top.

## Ordering (JLCPCB)

Upload `fab/sensor-head-lg580p-revA-gerbers.zip` as it is: 2 layers, 1.6 mm, 1 oz, HASL. For "Remove Order Number", choose **Specify a location**: `JLCJLCJLCJLC` is printed inside the SparkFun outline. No assembly needed.

## Checked / not yet checked

Checked:
- ERC and DRC (with schematic parity) are clean, with 0 unconnected pads.
- J5/J6 pad positions and H5–H8 positions, read back from the finished board file, match the SPEC.md table to 0.01 mm (relative to J5 pin 1): rows 40.64 mm apart, same left end, holes at −11.43/+34.29, +1.27/+39.37.
- Every J5/J6 pad carries the net in the SPEC.md table; the no-connect pins are unconnected.

Not yet checked:
- **Nothing is built or ordered.** No board has been fabricated or fit-checked.
- **The SparkFun hole and header positions come from SparkFun's KiCad file** (via SPEC.md), not from measuring a real board. Print `fab/sensor-head-lg580p-revA-print-letter.pdf` at 100 %, check the 100 mm bar, and lay the SparkFun board on it before ordering.
- **Stack height** (8.5 mm socket + header plastic ≈ 11 mm) is from typical part dimensions. Check the actual sockets and headers you buy against 11 mm standoffs.
- **SMA position** (flush with the board edge) assumes ~7.5 mm of overhang past the SparkFun outline, from its drawing.
- The USB-C marker position is approximate (about +29.2 mm from J5 pin 1, per SPEC.md).
- The LG580P firmware driver is tested only on the host, never against a real receiver (see [firmware/README.md](../../firmware/README.md)), and the receiver's heading performance on this baseline is untested.
- The bench power test and CoreS3 SE 5 V check from the UM982 README apply here too and haven't been done.
