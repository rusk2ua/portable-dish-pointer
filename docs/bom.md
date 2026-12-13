# Bill of materials (draft)

| Qty | Item | Status | Notes |
|---|---|---|---|
| 1 | UM982 dual-antenna heading board: ArduSimple simpleRTK3B Compass (alternates: Holybro H-RTK UM982, generic UM982 board) | to buy | Check current pricing before ordering |
| 2 | Identical multi-band (L1/L2/L5) active helical GNSS antennas, SMA | to buy | Must be a matched pair; standard single-band antennas won't work |
| 2 | Short SMA coax runs of equal length | to buy | |
| 2 | Short masts / standoffs | to make | Antenna phase centers above the dish rim |
| 1 | BNO085 breakout, Adafruit 4754 (PS0/PS1 straps for UART-RVC) | ordered (Digi-Key); confirm delivery | Strap for UART-RVC |
| 1 | ST IIS2ICLX inclinometer on STEVAL-MKI209V1K adapter (Digi-Key) | **on hand** (delivered 2026-12-13) | I2C at 3.3 V; add pull-ups; mount flat, X along boresight, within 5–10 cm of the pan axis |
| 1 | ADXL345 breakout | on order | Bench stand-in only |
| 1 | M5Stack CoreS3 SE | **on hand** | No internal IMU |
| 1 | 13 V → 5 V buck converter: fixed-5 V synchronous module (e.g. Mini560-style), rated ≥ 3 A | to buy (Amazon multipack) | Check ripple on the scope at ~1 A; add ferrite + 22–47 µF on the output |
| 1 | Grove-to-STEMMA QT/Qwiic cables | ordered (Digi-Key) | CoreS3 SE Port A to the sensor breakouts |
| 1 | Multi-conductor cable, platform → display, < 1 m | to buy | 2 UARTs + I2C (or sensor link) + 5 V + GND |
| 1 | Weatherproof enclosure for the sensor head on the board | to buy | |
| 1 | Clear-front rain cover for the CoreS3 SE | to buy/make | |
