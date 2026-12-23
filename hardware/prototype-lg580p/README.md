# Sensor-head prototype, LG580P option (SparkFun GPS-28019)

The same hand-wired ElectroCookie prototype as [`../prototype/`](../prototype/README.md), with one change: the GNSS heading receiver is the **SparkFun Quad-band GNSS RTK Breakout, LG580P (GPS-28019)** instead of the ArduSimple simpleRTK3B Compass (UM982). Everything else is identical: power in, reverse-polarity protection, the 5 V buck, the 3.3 V LDO, the BNO085 and IIS2ICLX adapter in sockets, the hole positions, and the 8-wire Cat6 cable to the CoreS3 SE. Only section 7 of the drawing (rows 25–30, column A) differs.

The UM982 build stays the primary option. This one is here in case the price of the SparkFun board, or of the UM982 boards, makes it the better buy.

![Sensor head prototype, LG580P option](proto-sensor-board-lg580p.png)

Both drawings come from the same generator, so a fix to the shared part of the layout lands in both:

```
cd ~/dev/Claude/portable-dish-pointer
python3 hardware/prototype/make_proto.py hardware/prototype-lg580p --variant lg580p
```

It runs the same net check (one net per strip, no hole used twice) and writes [`proto-sensor-board-lg580p-nets.txt`](proto-sensor-board-lg580p-nets.txt).

## The SparkFun board

Facts below are from SparkFun's own KiCad files (`SparkFun_GNSS_LG580P.kicad_pcb`, GitHub repo sparkfun/SparkFun_GNSS_LG580P) and its hardware overview.

| Item | Value |
|---|---|
| Board outline | 50.8 × 43.2 mm (2.0 × 1.7 in) in the KiCad file. SparkFun's hookup guide text says "1.70 × 1.80 in", but its own dimension drawing and PCB give 2.0 × 1.7 in. The SMA jacks stick out about 7.5 mm past the antenna edge. |
| Mounting holes | 4 × 3.1 mm (4-40), on a 45.72 × 38.1 mm (1.8 × 1.5 in) rectangle |
| Top PTH row (1 × 9) | GND, 5V, 3V3, TX2, RX2, CS, PICO, POCI, SCK (left to right, antenna edge on the right) |
| Bottom PTH row (1 × 10) | GND, 3V3, SDA, SCL, SRDY, RTK, PPS, RST, 3V3_EN, EVENT |
| Row spacing | 40.64 mm (1.6 in) between the two rows, both on the 0.1 in grid with the same left end |
| Power | 5 V on the 5V pin feeds an RT9080 LDO (1.2–5.5 V in, ≥ 3.5 V recommended) that makes the board's 3.3 V. **The 3V3 pins are that LDO's output: don't connect them to this board's 3.3 V rail.** |
| Current | 116 mA tracking, 98 mA acquisition (LG580P module, SparkFun's figures) |
| Logic | 3.3 V on every UART and on PPS |
| UART2 | TX2 / RX2 PTH pins (also on the BlueSMiRF header). TX2 is the module's output (pin 20), RX2 its input (pin 19). Default 460800 baud. |
| UART3 | 4-pin JST-GH (G, R, T, V): not used here |
| Update rate | 10 Hz default, 20 Hz max |
| Antennas | Two SMA jacks, Antenna-1 and Antenna-2. SparkFun says the module powers an active antenna's LNA, so no bias tee is needed. |

## Mounting and the harness

The SparkFun board mounts **next to the ElectroCookie board** on its own 4-40 standoffs, as the simpleRTK3B does in the UM982 build. Its two header rows are 1.6 in apart, wider than the half-size board's A–J span, so it can't plug into the strips.

Run five short wires (or solder a header and use Dupont leads) from its PTH pins:

| SparkFun pin | Row | ElectroCookie hole | Net | Also goes to |
|---|---|---|---|---|
| 5V | top | A25 | +5 V | B25 → inner left rail |
| RX2 | top | A26 | LG_RX (data into the GNSS) | cable pin 5 (B26), test loop E26 |
| TX2 | top | A27 | LG_TX (data from the GNSS) | cable pin 4 (B27), test loop E27 |
| PPS | bottom | A28 | LG_PPS | cable pin 8 (B28), test loop E28 |
| — | | A29 | empty | |
| GND | top | A30 | GND | B30 → outer left rail |

Rows 25–30 left share strips with the STEVAL adapter's unconnected pins 7–12, as in the UM982 build.

The cable to the CoreS3 SE is pin-for-pin the same as the UM982 build: TX2 → G18, RX2 ← G17, PPS → G10 (see the cable table in [`../prototype/README.md`](../prototype/README.md#the-cable-to-the-cores3-se-cat6-t568b)).

## Parts that differ from the UM982 build

| Qty | Part | Notes |
|---|---|---|
| 1 | SparkFun GPS-28019 (LG580P quad-band heading breakout) | Replaces the simpleRTK3B Compass |
| 4 | 4-40 standoffs and screws | For the SparkFun board |
| 5 | Short hookup wires, or a header strip + Dupont leads | Replaces the 1 × 6 header and JST-GH pigtail |
| 2 | Quad-band (L1/L2/L5/E6) helical antennas with SMA, or SMA-to-whatever coax | Check the connector: the SparkFun board has SMA jacks |

Every other part is in the UM982 parts list.

## What has and hasn't been checked

Checked:
- The net check, and pytest tests that pin the LG580P hookup and confirm everything outside rows 25–30 matches the UM982 build.
- Pin names and positions, hole pattern, outline and UART directions, read out of SparkFun's KiCad PCB file (pad nets and the module's pin functions), and cross-checked against SparkFun's dimension drawing.

Not checked:
- Nothing has been built, and no LG580P has been on the bench.
- **The LG580P firmware driver has never run against a real receiver.** It is tested only on the host. The driver sets the 20 Hz heading output (the LG580P defaults to 460800 baud and 10 Hz); confirm on the bench that it really reaches 20 Hz without a save and restart. See [firmware/README.md](../../firmware/README.md).
- Heading performance of the LG580P on this project's short baseline. Compare Quectel's specs with the UM982's before buying.
- Everything under "Not checked" in the UM982 prototype README applies here too.
