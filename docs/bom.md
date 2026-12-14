# Bill of materials (draft)

| Qty | Item | Status | Notes |
|---|---|---|---|
| 1 | UM982 dual-antenna heading board: ArduSimple simpleRTK3B Compass (alternates: Holybro H-RTK UM982, generic UM982 board) | to buy | Check current pricing before ordering |
| (1) | *Alternate:* SparkFun GPS-28019, Quectel LG580P quad-band heading breakout | option | Replaces the UM982 board if the price is better. 4-40 holes, SMA jacks, 5 V in. Builds: hardware/prototype-lg580p/, hardware/pcb-lg580p/. Needs 4 × 11 mm standoffs and 1×9 + 1×10 male headers on the SparkFun board (female sockets on the PCB). |
| 2 | Identical multi-band (L1/L2/L5) active helical GNSS antennas, SMA | to buy | Must be a matched pair; standard single-band antennas won't work |
| 2 | Short SMA coax runs of equal length | to buy | |
| 2 | Short masts / standoffs | to make | Antenna phase centers above the dish rim |
| 1 | BNO085 module: GY-BNO08X (1×10 header: VCC GND SCL SDA AD0 CS INT RST PS1 PS0) | **on hand** | PS0 high, PS1 low for UART-RVC; feed 3.3 V. (Adafruit 4754 also ordered from Digi-Key.) |
| 1 | ST IIS2ICLX inclinometer on STEVAL-MKI209V1K adapter (Digi-Key) | **on hand** (delivered 2026-12-13) | I2C at 3.3 V; add pull-ups; mount flat, X along boresight, within 5–10 cm of the pan axis |
| 1 | ADXL345 breakout | on order | Bench stand-in only |
| 1 | M5Stack CoreS3 SE | **on hand** | No internal IMU |
| 1 | 13 V → 5 V buck converter: fixed-5 V synchronous module (e.g. Mini560-style), rated ≥ 3 A | to buy (Amazon multipack) | Check ripple on the scope at ~1 A; add ferrite + 22–47 µF on the output |
| 1 | Grove-to-STEMMA QT/Qwiic cables | ordered (Digi-Key) | CoreS3 SE Port A to the sensor breakouts |
| 1 | Cat6 cable < 1 m + 2 RJ45 jacks | to buy | 8 conductors, T568B; pinout in hardware/prototype/README.md |
| 1 | M5Stack Proto module (M5-Bus) | to buy | Display-end breakout: UARTs only reach the CoreS3 SE through M5-Bus |
| 1 | Phoenix Contact 1729128, 2-pos 5.08 mm screw terminal | to buy | Rus's standard board power connector |
| 1 | SB540 Schottky, MCP1700-3302E/TO LDO, passives | to buy | See hardware/prototype/README.md |
| 1 | JST-GH 6-pin to 0.1" pigtail | to buy | simpleRTK3B Pixhawk port to the prototype board (UM982 option only) |
| 1 | Weatherproof enclosure for the sensor head on the board | to buy | |
| 1 | Clear-front rain cover for the CoreS3 SE | to buy/make | |
