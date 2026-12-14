# Sensor-head PCB, Rev A: design spec

The input for the KiCad 10 schematic and board. It's the same circuit as the prototype in [`../prototype/`](../prototype/README.md), plus the simpleRTK3B Compass plugged in as an Uno shield. Everything is through-hole and hand-soldered (CLAUDE.md, "PCB"). Fabricated at JLCPCB on 2 layers, bare board.

## Board

| Item | Value |
|---|---|
| Layers / thickness / finish | 2 layers, 1.6 mm FR-4, 1 oz, HASL (lead-free OK) |
| Size | At most 100 × 100 mm (JLCPCB's lowest price tier). Aim for about 100 × 80 mm. |
| Mounting | 4 × 3.2 mm unplated holes near the corners, with a 7.6 mm copper keep-out on both sides (as on remtlm), plus the Uno footprint's own 4 holes for the shield's standoffs |
| Design rules | JLCPCB 2-layer capabilities in KiCad's DRC. Use 0.25 mm signal tracks, 0.8 mm for +5 V / VIN / GND feeds, 0.2 mm clearance, and 0.3 mm minimum drill. |
| Copper pours | GND on both layers, stitched with vias |
| Silkscreen | Every connector pin named; J1 marked + and −; "pin 1" on U4 and U3; the Rev and date; `JLCJLCJLCJLC` in a clear spot for JLCPCB's order number |

## Placement

- **simpleRTK3B (A1)** sits over the Uno footprint as a shield, on 1 × 8, 1 × 6, 1 × 10 and 1 × 8 female headers. Nothing taller than about 5 mm goes inside its outline. Low parts (axial resistors, disc caps, the TO-92 LDO, test points) are OK there. Its SMA antenna connectors face the board edge, so the coax can leave cleanly.
- **Outside the Uno outline:** U3 (GY-BNO08X socket), U4 (DIL24 socket for the IIS2ICLX adapter), the buck module area, J1, J2 and J3.
- **J1 (power) and J3 (RJ45) on the same board edge,** so both cables come in from one side of the enclosure.
- **U4 near a mounting hole and the middle of the board.** The IIS2ICLX itself is on ST's separate sensor board on a flat cable, so U4's position doesn't set the elevation accuracy. It just needs room for the flat cable to leave.
- **The buck module area:** 30 × 20 mm keep-out on the top layer (no tall parts, silkscreen outline "Mini560 on foam tape"), with its four flying-lead pads (IN+, IN−, OUT+, OUT−) at the edges of the area. Put it away from U3 and U4, and away from the RJ45.
- **Test points** in a row along one edge, labeled.

## Parts and nets

Footprints are from KiCad's standard libraries, or close equivalents.

| Ref | Part | Footprint | Pins → nets |
|---|---|---|---|
| J1 | Phoenix Contact 1729128, 2-pos 5.08 mm screw terminal | TerminalBlock_Phoenix:TerminalBlock_Phoenix_MKDS-1,5-2-5.08_1x02_P5.08mm_Horizontal | 1 VIN_RAW, 2 GND |
| D1 | SB540, 40 V 5 A Schottky (reverse-polarity protection) | Diode_THT:D_DO-201AD_P15.24mm_Horizontal | A VIN_RAW, K VIN |
| C1 | 100 µF 35 V electrolytic | Capacitor_THT:CP_Radial_D8.0mm_P3.50mm | + VIN, − GND |
| U1 | Mini560 5 V buck module, on foam tape with flying leads | 4 × 1.6 mm-drill pads (or two 1 × 2 headers) | IN+ VIN, IN− GND, OUT+ +5V_BUCK, OUT− GND |
| FB1 | Ferrite bead, axial | Inductor_THT:L_Axial_L5.3mm_D2.2mm_P7.62mm_Horizontal (or a wire bead) | +5V_BUCK ↔ +5V |
| C2 | 47 µF 10 V electrolytic | Capacitor_THT:CP_Radial_D5.0mm_P2.00mm | + +5V, − GND |
| C3 | 100 nF ceramic | Capacitor_THT:C_Disc_D5.0mm_W2.5mm_P5.00mm | +5V, GND |
| U2 | MCP1700-3302E/TO, 3.3 V LDO | Package_TO_SOT_THT:TO-92_Inline | 1 GND, 2 +5V (VIN), 3 +3V3 (VOUT) |
| C4, C5 | 1 µF ceramic | C_Disc, 5 mm pitch | C4: +5V/GND at U2's input; C5: +3V3/GND at U2's output |
| C6, C7 | 100 nF ceramic | C_Disc, 5 mm pitch | +3V3/GND, one at U3 and one at U4 |
| D2, R1 | 3 mm LED + 2.2 kΩ | LED_THT:LED_D3.0mm; R_Axial 7.62 mm | +5V → D2 anode, D2 cathode → R1 → GND |
| U3 | GY-BNO08X (BNO085) in a 1 × 10 female socket | Connector_PinSocket_2.54mm:PinSocket_1x10_P2.54mm_Vertical | 1 VCC +3V3, 2 GND, 3 SCL (n/c), 4 SDA **BNO_TX**, 5 AD0 (n/c), 6 CS (n/c), 7 INT (n/c), 8 RST **BNO_RST**, 9 PS1 GND, 10 PS0 +3V3 |
| U4 | 24-pin 0.6" DIP socket for the STEVAL-MKIGIB2V1 adapter | Package_DIP:DIP-24_W15.24mm_Socket | 1 VDDIO +3V3, 2 VDD +3V3, 13 GND, 14 INT1 **IIS_INT1**, 19 CS +3V3, 20 **I2C_SCL**, 21 **I2C_SDA**, 22 SDO/SA0 **IIS_SA0**; all other pins n/c |
| JP1 | 3-pad solder jumper, default 1–2 bridged | Jumper:SolderJumper-3_P1.3mm_Bridged12_RoundedPad1.0x1.5mm | 1 GND, 2 IIS_SA0, 3 +3V3 (I2C address 0x6A as built, 0x6B if moved) |
| R2, R3 | 4.7 kΩ | R_Axial 7.62 mm | I2C_SDA → +3V3, I2C_SCL → +3V3 |
| J2 | 1 × 6 male header, for a JST-GH 6-pin to 0.1" pigtail from the simpleRTK3B's Pixhawk port | Connector_PinHeader_2.54mm:PinHeader_1x06_P2.54mm_Vertical | 1 +5V, 2 **UM_RX** (COM3 RX), 3 **UM_TX** (COM3 TX), 4 **UM_PPS**, 5 UM_EXTINT (n/c, test pad), 6 GND |
| J3 | RJ45 8P8C through-hole jack (cable to the CoreS3 SE) | Connector_RJ:RJ45_Amphenol_54602-x08_Horizontal or similar THT | 1 I2C_SDA, 2 GND, 3 I2C_SCL, 4 UM_TX, 5 UM_RX, 6 +5V, 7 BNO_TX, 8 UM_PPS; shield n/c |
| A1 | ArduSimple simpleRTK3B Compass as an Uno shield | Module:Arduino_UNO_R3_WithMountingHoles, with female headers | Power header: 5V → +5V, both GND → GND. **3V3, IOREF, VIN, RESET and every digital and analog pin: no connection.** |
| J4 | I2C expansion pad group (CLAUDE.md rule) | PinHeader_1x04_P2.54mm | SDA, SCL, +3V3, GND |
| R4, R5 | I2C expansion pull-up footprints, **DNP** (R2/R3 already pull the bus up) | R_Axial 7.62 mm | I2C_SDA → +3V3, I2C_SCL → +3V3 |
| TP1–TP12 | Test loops (Keystone 5000-series) | TestPoint:TestPoint_Keystone_5000-5004_Miniature | +5V, +3V3, GND, GND, UM_TX, UM_RX, UM_PPS, BNO_TX, I2C_SDA, I2C_SCL, BNO_RST, IIS_INT1 |
| H1–H4 | M3 mounting holes | MountingHole:MountingHole_3.2mm_M3 | — |

Signal directions, for the schematic's net labels:
- UM_TX: simpleRTK3B (UM982 COM3 TX) → CoreS3 SE G18
- UM_RX: CoreS3 SE G17 → simpleRTK3B (UM982 COM3 RX)
- UM_PPS: simpleRTK3B → CoreS3 SE G10
- BNO_TX: BNO085 (UART-RVC, 115200 8N1) → CoreS3 SE G7
- I2C_SDA / I2C_SCL: CoreS3 SE Port A (G2 / G1) ↔ IIS2ICLX

## Why the simpleRTK3B signals use a pigtail and not the Uno headers

ArduSimple documents the Pixhawk JST-GH port's pinout (pin 1 5V_IN, 2 COM3 RX, 3 COM3 TX, 4 timepulse, 5 EXTINT, 6 GND). Its user guide doesn't say which Uno header positions carry TX3/RX3 and the timepulse. Rev A takes power through the Uno power header and signals through J2 and the pigtail. Once the board is on the bench, the Uno positions of TX3/RX3/TPS can be confirmed with a meter, and Rev B can route them through the shield headers and drop J2.

## Outputs to produce

In `hardware/pcb/`:
- The KiCad 10 project (`sensor-head.kicad_pro`, `.kicad_sch`, `.kicad_pcb`). The schematic and board must agree: no "update PCB from schematic" differences.
- ERC and DRC reports with no errors. Unconnected-pad count: 0.
- `fab/sensor-head-revA-gerbers.zip`: Gerbers and Excellon drill, using JLCPCB's KiCad export settings.
- `sensor-head-revA-schematic.pdf`.
- `img/sensor-head-top.png` and `img/sensor-head-bottom.png` (3D renders or plots).
- `fab/sensor-head-revA-print-letter.pdf`: 1:1 pads, outlines and labels on US Letter with a 100 mm scale bar, for the paper fit check (as in remtlm).
- `sensor-head-bom.csv`.
- A README in the style of remtlm's `hardware/README.md`: ordering at JLCPCB, build notes, and an honest "checked / not yet checked" list.
