# Sensor-head PCB, LG580P option, Rev A: design spec

An alternative to the UM982 board in [`../pcb/`](../pcb/SPEC.md). It's the same circuit, but the GNSS receiver is the **SparkFun GPS-28019** (Quectel LG580P quad-band heading breakout), which plugs into two female header rows on this board. The prototype of this option is in [`../prototype-lg580p/`](../prototype-lg580p/README.md).

**Rule for this spec:** everything not listed under "Changes from the UM982 board" is copied unchanged from `../pcb/SPEC.md`: power chain, BNO085 socket, IIS2ICLX socket, JP1, pull-ups, J3 RJ45 pinout, J4 expansion pads with R4/R5 DNP, design rules, pours, silkscreen, outputs. Don't change anything in `../pcb/`.

## Changes from the UM982 board

- **Remove** A1 (the simpleRTK3B Uno shield footprint) and J2 (the 1 × 6 JST-GH pigtail header).
- **Add** J5, J6 (female header rows the SparkFun board plugs into) and H5–H8 (its standoff holes).
- **Rename the GNSS nets** UM_TX → LG_TX, UM_RX → LG_RX, UM_PPS → LG_PPS. Add LG_RST. J3 keeps the same pins: 4 LG_TX, 5 LG_RX, 8 LG_PPS.
- **Add TP13** (LG_RST). TP5–TP7 become LG_TX, LG_RX, LG_PPS.
- Board can be smaller than the UM982 board: the SparkFun board is 50.8 × 43.2 mm against the Uno's 68.6 × 53.3 mm. Stay at or under 100 × 100 mm.

## The SparkFun board's footprint

All positions come from SparkFun's KiCad PCB (`SparkFun_GNSS_LG580P.kicad_pcb`, repo sparkfun/SparkFun_GNSS_LG580P). Coordinates are relative to **J5 pin 1** (the top row's GND pin), in top view, with the SparkFun board face-up and its antenna edge to the **right**. +x is right and +y is down (KiCad convention). The male pins on the SparkFun board point down into J5/J6, so there's no mirroring.

| Feature | x (mm) | y (mm) |
|---|---|---|
| J5 pin 1 … pin 9 (top row, 1 × 9) | 0 … 20.32 (2.54 pitch) | 0 |
| J6 pin 1 … pin 10 (bottom row, 1 × 10) | 0 … 22.86 (2.54 pitch) | 40.64 |
| Mounting holes (4-40 / M3) | −11.43 and +34.29 | +1.27 and +39.37 |
| Board outline | −13.97 to +36.83 | −1.27 to +41.91 |
| SMA jacks (edge-mount, on the right edge) | stick out ~7.5 mm past x = +36.83 | +10.80 and +29.85 |
| USB-C (left edge) | at x = −13.97 | about +29.2 |

### Pins and nets

| Ref | Footprint | Pin: SparkFun name → net |
|---|---|---|
| J5 | Connector_PinSocket_2.54mm:PinSocket_1x09_P2.54mm_Vertical | 1 GND → **GND**, 2 5V → **+5V**, 3 3V3 → n/c, 4 TX2 → **LG_TX**, 5 RX2 → **LG_RX**, 6 CS, 7 PICO, 8 POCI, 9 SCK → n/c |
| J6 | Connector_PinSocket_2.54mm:PinSocket_1x10_P2.54mm_Vertical | 1 GND → **GND**, 2 3V3 → n/c, 3 SDA → n/c, 4 SCL → n/c, 5 SRDY → n/c, 6 RTK → n/c, 7 PPS → **LG_PPS**, 8 RST → **LG_RST**, 9 3V3_EN → n/c, 10 EVENT → n/c |
| H5–H8 | MountingHole:MountingHole_3.2mm_M3 | at the four standoff positions above |
| TP13 | TestPoint_Keystone_5000-5004_Miniature | LG_RST |

Why these choices:
- **3V3 pins stay unconnected.** On the SparkFun board they are the output of its own RT9080 LDO, fed from the 5V pin. Tying them to this board's MCP1700 output would put two regulators in parallel.
- **SDA/SCL stay unconnected.** The LG580P doesn't support I2C yet (SparkFun's overview), and leaving the SparkFun board off the bus keeps its Qwiic pull-ups off the IIS2ICLX bus.
- **UART2 over UART3.** UART2 is on the 0.1 in PTH row, so the same headers that hold the board carry the signals. UART3 is only on a JST-GH, which would need a pigtail again.
- **3V3_EN** is pulled up on the SparkFun board, so the LDO runs whenever 5 V is present. Leave it alone.
- **RST** (active low, the module's RESET_N) goes only to TP13, for a bench reset with a clip lead. There's no spare wire in the Cat6 cable.

Signal directions, for the schematic's net labels:
- LG_TX: SparkFun TX2 (LG580P UART2 TX, module pin 20) → CoreS3 SE G18
- LG_RX: CoreS3 SE G17 → SparkFun RX2 (LG580P UART2 RX, module pin 19)
- LG_PPS: SparkFun PPS → CoreS3 SE G10 (3.3 V)
- LG_RST: TP13 only

## Placement

- **SparkFun board (J5, J6, H5–H8):** antenna edge on a board edge. The SMA jacks should overhang the carrier, or end flush with it, so coax can leave cleanly. Put silkscreen outlines of the SparkFun board and the two SMA bodies on F.Silk, with the label "SparkFun GPS-28019 (LG580P), antenna edge →".
- **Stack height:** the SparkFun board sits on male headers in J5/J6. That's about 11 mm above this board (8.5 mm socket + 2.5 mm header plastic), so use 11 mm standoffs (M3 × 11 or 4-40 × 7/16 in). Under the SparkFun outline, only parts under ~8 mm tall: axial resistors, disc caps, the TO-92 LDO, test points. **No** C1 (8 mm electrolytic), J1, J3, U4 or the buck area under it.
- **USB-C clearance:** keep parts taller than ~8 mm out of a 25 × 15 mm zone left of the SparkFun board's USB-C, so a USB cable can plug in for configuration while it's mounted.
- Everything else follows the UM982 spec: J1 and J3 on the same edge, U4 near the middle and a mounting hole, the buck area away from U3/U4/RJ45, and the test points in a labeled row along one edge.

## Outputs to produce

In `hardware/pcb-lg580p/`, with file names using `sensor-head-lg580p` where the UM982 board uses `sensor-head`:
- The KiCad 10 project (`sensor-head-lg580p.kicad_pro`, `.kicad_sch`, `.kicad_pcb`). The schematic and board must agree.
- ERC and DRC reports with no errors. Unconnected-pad count: 0.
- `fab/sensor-head-lg580p-revA-gerbers.zip`, `fab/sensor-head-lg580p-revA-print-letter.pdf`.
- `sensor-head-lg580p-revA-schematic.pdf`, `img/sensor-head-lg580p-top.png`, `img/sensor-head-lg580p-bottom.png`, `sensor-head-lg580p-bom.csv`.
- A README in the same style as `../pcb/README.md`, with an honest "checked / not yet checked" list.
