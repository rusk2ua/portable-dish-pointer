# Sensor-head PCB, Rev A

A two-layer, all through-hole board that carries everything on the platform board except the antennas: power in with reverse-polarity protection, the 5 V buck, the 3.3 V LDO, the BNO085 and the IIS2ICLX adapter in sockets, the simpleRTK3B Compass as an Uno shield, the RJ45 for the cable to the CoreS3 SE, the I2C expansion pads and 12 test loops. It's the same circuit as the [prototype](../prototype/README.md). The spec it was built from is [`SPEC.md`](SPEC.md).

| | |
|---|---|
| Size | 100 × 90 mm, 2 layers, 1.6 mm FR-4, 1 oz, HASL |
| Parts | 41 footprints, all through-hole except the SA0 solder jumper (copper only) |
| Routing | 445 tracks, 21 signal vias, GND pour on both layers with 73 stitching vias |
| Tracks | 0.25 mm signals, 0.5 mm +3V3 and GND, 0.8 mm VIN_RAW / VIN / +5V_BUCK / +5V |
| Rules | 0.2 mm clearance, 0.3 mm minimum drill, 0.7/0.35 mm vias, 0.5 mm copper to edge, 0.5 mm hole to hole |
| Checks | ERC 0 errors 0 warnings; DRC 0 violations (errors and warnings), 0 unconnected pads, 0 schematic-parity issues |

![Top](img/sensor-head-top.png)

![Bottom](img/sensor-head-bottom.png)

## Files

| File | What it is |
|---|---|
| `sensor-head.kicad_pro`, `.kicad_sch`, `.kicad_pcb` | The KiCad 10 project. Open the `.kicad_pro`. |
| `sensor-head.pretty/` | Two project footprints: the Mini560 flying-lead area, and the Uno shield footprint without a courtyard (see below) |
| `fab/sensor-head-revA-gerbers.zip` | Gerbers and Excellon drill for JLCPCB |
| `fab/sensor-head-revA-print-letter.pdf` | Full-size print on US Letter with a 100 mm scale bar |
| `sensor-head-revA-schematic.pdf` | The schematic |
| `sensor-head-bom.csv` | Parts list, plus the things that aren't on the board (headers, pigtail, standoffs) |
| `reports/` | ERC and DRC reports, and the netlist the board was built from |
| `gen/`, `build.sh` | The generator scripts |

## How the board is made

Like the remtlm boards, the design lives in code. KiCad 10 is driven directly, with `kicad-cli` and KiCad's bundled Python (`pcbnew`):

1. `gen/design.py` is the circuit as a table: each part's symbol, value, footprint and pin-to-net map, straight from SPEC.md.
2. `gen/make_sch.py` writes the schematic from it, using symbols from KiCad's standard libraries. Each pin gets a short wire and a global label (or a +5V, +3V3 or GND power symbol). Unused pins get no-connect flags.
3. `kicad-cli` upgrades the schematic to KiCad 10 format, runs ERC and exports the netlist.
4. `gen/make_pcb.py` builds the board **from that netlist**: footprints, values, symbol links and every pad's net come from the schematic. The script adds only placement, the outline, keep-outs, silkscreen and the GND pours.
5. `gen/route.py` routes it. There's no Java on the Mac, so Freerouting isn't used. It's a two-layer A* maze router on a 0.25 mm grid that routes each net as a tree. Power nets go first and GND last, then it fills the pours and adds stitching vias.
6. `kicad-cli pcb drc --schematic-parity` checks the result, and `gen/fab.py` writes the outputs.

To rebuild everything (about 40 s), needing only KiCad 10 in `/Applications`:

```
cd ~/dev/Claude/portable-dish-pointer/hardware/pcb
./build.sh
```

To change the circuit, edit `gen/design.py`. For placement, edit `PLACE` in `gen/make_pcb.py`. Then rebuild. Hand edits made in KiCad are overwritten by the next `build.sh`, so once Rev A is ordered, either keep using the scripts or stop running them and work in KiCad from then on.

## Ordering (JLCPCB)

Upload `fab/sensor-head-revA-gerbers.zip` as it is. The defaults are right: 2 layers, 1.6 mm, 1 oz, HASL. Pick the mask color you like. Under "Remove Order Number", choose **Specify a location**: `JLCJLCJLCJLC` is printed inside the shield outline, under the simpleRTK3B. No assembly, BOM or CPL needed.

## Layout

- **simpleRTK3B Compass (A1)** stands on Uno-pattern female headers (1×8, 1×6, 1×10, 1×8) in the upper right. Its antenna end (where the Uno's USB and power jacks would be) is at the right-hand edge, marked "antenna end >". Inside its outline are only low parts: R2, R3, C3, C4, C5 and U2. Nothing there is taller than the TO-92.
- **Power in, top left:** J1 (wire entry toward the left edge, + on top), D1, C1, then the Mini560 area on foam tape below them. The four flying-lead pads are labeled IN+, IN−, OUT+, OUT−. FB1, C2 and the power LED are under it.
- **J1 and J3 (RJ45) are both on the left edge,** so both cables enter from one side. The RJ45 opening faces left.
- **U4** (DIL24 socket for the STEVAL adapter) is along the bottom middle, with JP1 just above its pin-22 corner and C7 at its pin-1 end.
- **U3** (GY-BNO08X socket) is at the bottom right. The module lies flat over the area marked on the silkscreen, chip up, as on the prototype. Nothing is placed under it. **Solder a 1 × 10 right-angle male header to the module** (not the straight one it ships with), so it lies flat in the vertical socket. Standing upright would put the BNO085's yaw axis horizontal, and the RVC yaw output would be useless.
- **J4** (I2C expansion: SDA, SCL, 3V3, GND from the square pad) and the DNP pull-up footprints R4/R5 are at the bottom left.
- **Test loops** TP1–TP12 run along the top edge, each labeled with its net.
- **Mounting:** four 3.2 mm unplated corner holes, plus the shield footprint's own four. Each of the eight has a 7.6 mm copper keep-out on both sides, so standoffs and screws touch no copper.

## Build notes

- **Not on the board, but needed:** the Uno female header set, a JST-GH 6-pin to 0.1" pigtail for J2, the STEVAL-MKI209V1K adapter, and standoffs (listed at the end of the BOM).
- **Check J2 against the pigtail.** J2 runs 5V, RX, TX, PPS, EXT, GND from the square pad, the same order as the simpleRTK3B's Pixhawk port (JST pins 1–6). EXT (UM_EXTINT) isn't connected on the board.
- **Only 5V and GND go through the Uno headers** to the shield. Every other Uno pin is unconnected (SPEC.md, "Why the simpleRTK3B signals use a pigtail").
- **JP1 (SA0)** is made with its left pair (pads 1–2) bridged by a copper strip: SA0 to GND, address **0x6A**. For 0x6B, cut the strip and bridge pads 2–3 with solder.
- **Mini560:** go by the labels printed on your module, not the board, when you solder its leads.
- **Power test before the sockets are filled:** with a current-limited 13.8 V supply, TP1 should read 5.0 V and TP2 3.3 V. Reverse the supply briefly: no current, 0 V on both.
- **The CoreS3 SE running from this 5 V over the cable** still needs the bench check described in the prototype README.

## Footprint choices and substitutions

| Ref | SPEC.md asked for | Used | Why |
|---|---|---|---|
| FB1 | `Inductor_THT:L_Axial_L5.3mm_D2.2mm_P7.62mm_Horizontal` | `L_Axial_L5.3mm_D2.2mm_P7.62mm_Horizontal_Vishay_IM-1` | KiCad 10's name for the same 5.3 × 2.2 mm, 7.62 mm-pitch footprint |
| A1 | `Module:Arduino_UNO_R3_WithMountingHoles` | `sensor-head:Arduino_UNO_R3_Shield` | The same footprint with its courtyard removed, so the low parts under the shield don't count as overlaps, and without the USB and jack silkscreen that would hang off the board edge. Pads and holes are unchanged. |
| U1 | 4 × 1.6 mm pads | `sensor-head:Mini560_FlyingLeads_30x20mm` | 30 × 20 mm outline with the courtyard over the whole area, 1.6 mm holes on 3 mm pads |
| J3 | RJ45 THT | `Connector_RJ:RJ45_Amphenol_54602-x08_Horizontal` | As the spec suggested (unshielded, no LEDs) |
| U3 | 1 × 10 socket | `PinSocket_1x10_P2.54mm_Vertical` | No module mounting holes, as the spec said. The silkscreen marks where the body lies. |

## What has and hasn't been checked

Checked:
- ERC: 0 errors, 0 warnings (`reports/sensor-head-erc.rpt`).
- DRC with all severities: 0 violations, 0 unconnected pads, 0 schematic-parity issues (`reports/sensor-head-drc.rpt`).
- The board was built from the schematic's own netlist, and parity confirms they agree.
- Every pin-to-net assignment in `gen/design.py` matches SPEC.md's parts table. The MCP1700 TO-92 symbol is pin 1 GND, 2 VIN, 3 VOUT, the same as Microchip's datasheet.
- The GY-BNO08X pin order matches Rus's photo of his modules (VCC, GND, SCL, SDA, AD0, CS, INT, RST, PS1, PS0).
- The board is under 100 × 100 mm (JLCPCB's lowest price tier).

Not yet checked:
- Nothing has been ordered or built.
- **The paper fit check.** Print the Letter PDF and check the Uno header pattern against the simpleRTK3B, the DIP-24 against the STEVAL adapter, the RJ45 jack you buy against the Amphenol 54602 footprint, and J1.
- **Which end of the simpleRTK3B its SMA connectors are on.** The board puts them at the Uno's USB/jack end, facing the right-hand edge. ArduSimple's datasheet pinout photo agrees: the power header runs GND, GND, 5V_IN … IOREF toward the SMA end, and IOREF is the USB end of an Uno power header. Confirm it on the real board.
- **That nothing on the simpleRTK3B's underside hits the low parts** under it. Its own components and the female header height set the gap (about 8.5 mm with standard Uno headers).
- **J1's wire entry direction** is taken from KiCad's footprint and 3D model (entry toward the left edge). Confirm it on the print.
- The routing is from a simple script router, not Freerouting. It meets the design rules, but a person laying it out by hand would make some paths shorter. The longest are the +5V and +3V3 runs to the test loops and J3. None of it carries more than a few hundred mA.
- The GY-BNO08X body area on the silkscreen comes from Rus's photo (about 15 × 25 mm), not a measurement.
- The ArduSimple Uno header positions of TX3/RX3/PPS are still unconfirmed (that's why J2 exists in Rev A).
