# Datasheet notes

Key facts pulled from the vendor PDFs in `datasheets/` (local only, git-ignored). Section and page references are to the versions listed in [references.md](references.md). Re-check the source before relying on a number in a design.

## Unicore UM982 (User Manual R1.7, Product Brief)

| Item | Value |
|---|---|
| Function | All-constellation, multi-frequency RTK positioning + dual-antenna heading; rover or base |
| Antenna inputs | ANT1_IN = master, ANT2_IN = slave |
| Heading accuracy (RMS) | 0.1° / 1 m baseline |
| Update rate | 20 Hz positioning & heading; 20 Hz raw observations |
| Initialization | < 5 s typical, > 99.9 % reliability |
| Cold start (TTFF) | < 30 s |
| Supply | VCC 3.0–3.6 V (3.3 V typ), max ripple 50 mV |
| Current / power | 180 mA typ, 300 mA max; ~600 mW (measured at dual-antenna 10 Hz PVT + RTK + heading) |
| Interfaces | 3× UART (I2C, SPI, CAN reserved/not supported) plus PPS and EVENT |
| Data formats | NMEA-0183, Unicore binary/ASCII, RTCM 3.x |
| Antenna gain needed | 18–36 dB total at input (30 dB typ) |
| Antenna feed | External antenna bias supply recommended, on a **separate rail from VCC** (§3.2) |
| Operating temp | −40 to +85 °C |

## ArduSimple simpleRTK3B Compass (AS-RTK3B-UM982-L125-NH-00, datasheet 2026-07-13)

| Item | Value |
|---|---|
| Heading accuracy | 0.14° at 1 m separation; 0.03° at 5 m |
| Update rate | Default 1 Hz. Standalone/SBAS GNSS + attitude up to 50 Hz; RTK + attitude up to 20 Hz |
| Start-up | Cold < 35 s, warm < 10 s, re-acquisition 1 s |
| Interfaces | USB, UART, XBee socket, timepulse, event |
| Antennas | **Not included; needs 2 multi-band (L1/L2/E5b) antennas.** A standard GNSS antenna gives poor performance. |
| Docs | User guide, the "how to configure Unicore UM980/981/982" tutorial, and a STEP model (links in references.md) |

## CEVA BNO08x (BNO080/BNO085 datasheet v1.17)

| Item | Value |
|---|---|
| UART-RVC mode | Selected by PS1 = GND, PS0 = VDDIO. 115200 8N1, TX-only, **100 Hz** |
| RVC packet | 19 bytes: `0xAAAA` header, index (0–255), yaw/pitch/roll as int16 in 0.01° units, x/y/z accel in mg, 2 reserved/MI-MR bytes (BNO086), reserved, checksum |
| Yaw | ±180°, relative to power-on (not north-referenced), which is why GNSS corrects it |
| Clock | UART modes require the external crystal/clock; the internal oscillator isn't accurate enough |
| Game Rotation Vector | Accel + gyro only, no magnetometer. The right choice in a distorted magnetic field (SH-2 mode, if we move off RVC later) |
| Gyro rotation vector | Up to 1 kHz (SH-2 mode); an option if RVC's 100 Hz ever proves too slow |
| Supply | VDD 2.4–3.6 V, VDDIO 1.7–3.6 V (VDD must come up first) |
| BOOTN | Pull high via 10 kΩ; bring it to a GPIO if firmware updates (DFU) are wanted |

## u-blox ZED-F9P moving-base application note (UBX-19009093 R03)

Background reference. We're not using the F9P, but the antenna guidance applies to any dual-antenna heading system.

- Heading antennas should be **identical, on identical ground planes, and in the same plane/orientation** (§2.1).
- **Helix antennas need no ground plane.** Patch antennas on short baselines need a uniform ground plane (10 cm circular is best), or the phase-center offset adds error (§2.1.1).
- Mount the antennas **above surrounding structures** to avoid multipath and obscuration (§2.1.2).
- A moving base on the F9P runs at 5 Hz (§2.3.2). This is why we use the UM982 instead.

## M5Stack CoreS3 SE (from M5Stack docs; no PDF)

- ESP32-S3, dual-core 240 MHz, 16 MB flash, 8 MB PSRAM, 2.0" 320×240 capacitive touch IPS.
- **No camera, proximity sensor, IMU (BMI270) or magnetometer (BMM150)**, unlike the CoreS3. CoreS3 library code for those parts doesn't apply.
- Grove output current: 5 V / 680 mA on USB power; 4.2 V / 940 mA on battery.
- Internal I2C addresses in use: AXP2101 0x34, AW88298 0x36, FT6336U 0x38, ES7210 0x40, BM8563 0x51, AW9523 0x58.
