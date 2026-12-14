# Sensor-head prototype on ElectroCookie boards

A hand-wired version of the Phase 6 sensor-head board, built before the KiCad board is ordered. The circuit is the same as the PCB's: power in, reverse-polarity protection, the 5 V buck, a 3.3 V LDO, the BNO085 and the IIS2ICLX adapter in sockets, the simpleRTK3B Compass's JST-GH port, and the 8-wire Cat6 cable to the CoreS3 SE.

**The board:** an ElectroCookie half-size solderable breadboard (88.9 × 52.1 mm), rows 1–30. In each row, holes A–E are joined, and holes F–J are joined separately. Two rail strips run the full length on each long side. Holes are named the way they're printed on the board (C12 is row 12, column C).

![Sensor head prototype](proto-sensor-board.png)

`make_proto.py` draws the board and runs a net check: every strip carries one net, and no hole is used twice. It writes the net list to [`proto-sensor-board-nets.txt`](proto-sensor-board-nets.txt). To regenerate the files:

```
cd ~/dev/Claude/portable-dish-pointer
python3 hardware/prototype/make_proto.py hardware/prototype
```

## What goes where on the platform

| Item | Mounting |
|---|---|
| This board | On standoffs, at the pan axis of the platform board |
| simpleRTK3B Compass | **Next to this board for the prototype**, on its own standoffs, with a short JST-GH 6-pin pigtail to A25–A30. On the PCB it plugs in as a shield instead. Its Uno mounting holes land on the half-size board's rail strips, so stacking it on this board doesn't work. |
| IIS2ICLX sensor board (from the STEVAL-MKI209V1K kit) | On ST's flat cable from the DIL24 adapter. Bolt it flat and stiff, **X arrow along the boresight**, within 5–10 cm of the pan axis (docs/design.md, "Elevation"). |
| RJ45 jack for the display cable | On the enclosure wall, wired to the board (see the cable table below) |
| Helical antennas | At the two ends of the platform board, coax to the simpleRTK3B (ANT1 rear, ANT2 front) |

## Parts

| Qty | Part | Notes |
|---|---|---|
| 1 | ElectroCookie half-size solderable breadboard | |
| 1 | Phoenix Contact 1729128, 2-position 5.08 mm screw terminal | Rus's standard board power connector. Its 5.08 mm pitch lands on every other 0.1" hole (I1, I3). |
| 1 | SB540 Schottky diode, 40 V 5 A (DO-201AD) | Reverse-polarity protection. A reversed supply can't drive current through it. About 0.4 V drop at the board's ~0.3 A. |
| 1 | 100 µF 35 V electrolytic | Buck input |
| 1 | Mini560 fixed 5 V buck module | 5–20 V in (vendor listing), so 13.8 V LiFePO4 is well inside. On foam tape with flying leads. |
| 1 | Ferrite bead, slip-on | On the buck's OUT+ lead |
| 1 | 47 µF 10 V electrolytic, 3 × 100 nF ceramic | 5 V and 3.3 V rail bypass |
| 1 | MCP1700-3302E/TO, 3.3 V 250 mA LDO (TO-92) | Pin 1 GND, 2 VIN, 3 VOUT (Microchip datasheet). Max input 6 V, so it runs from the 5 V rail only. |
| 2 | 1 µF ceramic | LDO in and out (datasheet minimum 1 µF on the output) |
| 2 | 4.7 kΩ | I2C pull-ups to 3.3 V |
| 1 | 2.2 kΩ + LED | 5 V power LED |
| 1 | 24-pin 0.6" DIP socket | For the STEVAL-MKIGIB2V1 DIL24 adapter |
| 1 | 1 × 10 female header, plus a 1 × 10 right-angle male header for the module | GY-BNO08X socket. The right-angle header lets the module lie flat. Standing upright would turn the BNO085's yaw axis horizontal. |
| 1 | 1 × 6 male header + JST-GH 6-pin to 0.1" pigtail | simpleRTK3B Pixhawk port |
| 1 | RJ45 jack or breakout, Cat6 cable < 1 m | To the CoreS3 SE |

## Nets that matter

| Signal | Where | Notes |
|---|---|---|
| +13.8 V in | I1 (terminal +) | Through SB540 to row 7 right |
| +5 V | inner left rail | Buck output; feeds the LDO, LED, simpleRTK3B (JST pin 1), and the cable to the CoreS3 SE |
| +3.3 V | inner right rail | LDO output; IIS2ICLX VDD/VDDIO/CS, I2C pull-ups, BNO085 VCC and PS0 |
| GND | both outer rails, tied under the board at row 1 | |
| BNO085 TX | row 15 right (module SDA pin) | UART-RVC, 115200 8N1, 100 Hz |
| UM982 COM3 RX / TX / PPS | rows 26 / 27 / 28 left | simpleRTK3B JST-GH pins 2 / 3 / 4 |
| I2C SDA / SCL | rows 22 / 23 right | IIS2ICLX at **0x6A** (SA0 strapped to GND) |

## The cable to the CoreS3 SE (Cat6, T568B)

Each signal shares a twisted pair with a power or return conductor, the usual arrangement for I2C on Cat5/6. At the display end, the wires go to an M5Stack Proto module stacked on the CoreS3 SE's M5-Bus.

| RJ45 pin | Color (T568B) | Signal | Sensor board | CoreS3 SE (M5-Bus pin, GPIO) |
|---|---|---|---|---|
| 1 | white/orange | I2C SDA | G22 | 19, G2 (Port A SDA) |
| 2 | orange | GND | right GND rail | 1, 3 or 5 |
| 3 | white/green | I2C SCL | G23 | 20, G1 (Port A SCL) |
| 6 | green | +5 V | left +5 V rail (row 16) | 28, 5V |
| 4 | blue | UM982 COM3 TX (data from the GNSS) | B27 | 15, G18 (PC_RX) |
| 5 | white/blue | UM982 COM3 RX (data to the GNSS) | B26 | 16, G17 (PC_TX) |
| 7 | white/brown | BNO085 TX | J15 | 22, G7 |
| 8 | brown | UM982 PPS | B28 | 2, G10 |

The CoreS3 SE takes its 5 V in through M5-Bus pin 28. Per M5Stack's docs, the power direction on that pin is set through the AXP2101 and AW9523B (`BUS_OUT_EN`), so the firmware has to turn the bus output off before the CoreS3 SE can run from this supply. That's not verified yet; check it on the bench with a current-limited supply first.

## Build order and checks

1. Meter check on the bare board: the two inner rails must not be connected to each other or to either outer rail.
2. Flat parts and jumpers first, including the underside links (dashed in the drawing): the GND rail tie at row 1, A11 → +3.3 V rail, and B19 → +3.3 V rail.
3. Power section: terminal, SB540, 100 µF. Then the buck on foam tape with short leads.
4. **Power test with nothing in the sockets.** Use a current-limited supply at 13.8 V. Row 7 right should read about 13.4 V, the inner left rail 5.0 V, and the inner right rail 3.3 V. Reverse the supply leads briefly: there should be no current and 0 V on the rails.
5. LDO, then the sockets, pull-ups and straps. Recheck 3.3 V.
6. Plug in the GY-BNO08X (VCC at I18, PS0 at I9) and the STEVAL adapter (pin 1 at D19). With power on, J15 should show 100 Hz RVC packets at 115200 baud on a scope or USB-serial adapter.

## What has and hasn't been checked

Checked:
- The net check in `make_proto.py`: one net per strip, no hole used twice.
- The pinouts used here come from the manufacturers' documents: STEVAL-MKI209V1K schematic pack (ST, adapter pins 1 VDDIO, 2 VDD, 13 GND, 19 CS, 20 SCL, 21 SDA, 22 SDO/SA0; pins 7–12 unconnected; no I2C pull-ups on the kit), the simpleRTK3B Compass user guide (JST-GH pinout), the CoreS3 SE docs (M5-Bus pinout), and the MCP1700 datasheet (TO-92 pinout).
- The GY-BNO08X pin order comes from Rus's photo of his modules.

Not checked:
- Nothing has been built yet.
- The ElectroCookie half-size board's rail layout (which rail is outer, and whether the power-jumper pads link anything) comes from photos. Meter-check it before you solder.
- The Mini560's pad labels vary between makers. Go by the labels printed on your module.
- Whether the GY-BNO08X has its own regulator. Feeding it 3.3 V is safe either way.
- The CoreS3 SE running from M5-Bus 5 V (see above).
