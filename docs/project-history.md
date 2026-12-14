# Project history and decision log

How this project got to where it is, so a fresh Claude session (desktop Project or Claude Code) starts with the reasoning as well as the decisions. Current decisions live in [CLAUDE.md](../CLAUDE.md); this file explains them.

## Origin (Dec 8, 2026)

The idea came up during RP2350 project planning ([rp2350-project-ideas](https://github.com/rusk2ua/rp2350-project-ideas)). The problem: for portable 10/24 GHz operating, Rus needs accurate azimuth quickly, at night or in rain, held for the whole session, with fast updates while turning the dish by hand and a large readout. Elevation is wanted too, with a calibrated offset for the offset-fed dish.

## Decisions and the alternatives they beat

| Decision | Chosen | Rejected, and why |
|---|---|---|
| Azimuth source | Unicore UM982 dual-antenna RTK heading (one chip, two antennas, up to 20 Hz) | **Two ordinary GPS modules** (NEO-6M/M8): meter-level position error turns into tens of degrees of heading error over a 0.9 m baseline. **Two u-blox ZED-F9Ps in moving-base mode:** u-blox caps a moving base at 5 Hz, too slow for 20–30°/s slews. **Magnetometer:** useless next to the station's steel, PA and transverter. |
| Receiver support (2026-12-13) | Firmware supports both the UM982 and the Quectel LG580P (SparkFun GPS-28019), picked per build environment, so the board can be switched if prices change | Dropping the UM982 when the LG580P option was added. |
| Expected accuracy | ~0.12–0.16° RMS at ~0.9 m baseline | Unicore rates 0.1°/1 m; ArduSimple says 0.14° at 1 m. Requirement is 0.5°. |
| Smooth slewing | BNO085 gyro in UART-RVC mode (100 Hz), corrected by GNSS heading with latency compensation | GNSS alone at 20 Hz moves 1.5° per update at 30°/s and would look jumpy. |
| Display / brain | M5Stack CoreS3 SE (on hand) | An RP2350 + OLED would work but needs more building. The CoreS3 SE has **no IMU**, so all sensors sit on the platform board and the display can go anywhere. |
| Elevation sensor | **ST IIS2ICLX** (< 0.075 mg/°C drift, $33 on the STEVAL adapter), delivered Dec 13 | **ADXL345** (~$3): 0.4–0.8 mg/°C, so ~0.2–0.5° error per 10 °C swing. Kept as a bench stand-in only. **ADXL355** (remtlm's sensor): good (≤ 0.15 mg/°C) but $47+ for an eval board, SPI on that board. **Murata SCL3300:** $78–112, SPI only. Comparison board: [elevation sensor options](https://claude.ai/artifact/VN9yxQyBrgWCx5HJVbLaP1). **nRF52840 Sense** (IMU on board): not needed; Rus already has tilt sensors. |
| Calibration | Peak on 10 GHz sun noise, press SUN CAL; firmware computes sun az/el from the UM982's own position and time | Survey or compass alignment each setup (violates R7). |
| 13 V → 5 V power | Generic fixed-5 V synchronous buck module (Amazon multipack), checked for ripple, plus ferrite/LC filtering | Traco TSR 2-2450 at Digi-Key (~$6+) works but costs more; Pololu not carried by Digi-Key. |

## Hardware status (Dec 13, 2026)

| Part | Status |
|---|---|
| M5Stack CoreS3 SE | on hand |
| IIS2ICLX on STEVAL-MKI209V1K | on hand (delivered Dec 13) |
| ADXL345 breakout | on order (bench stand-in) |
| BNO085 (Adafruit 4754), Grove/STEMMA QT cables | ordered from Digi-Key with the IIS2ICLX; confirm delivery |
| Fixed-5 V buck modules | to buy (Amazon) |
| UM982 board (ArduSimple simpleRTK3B Compass or Holybro) and a matched pair of multi-band helical antennas | to buy |

Also on the bench, for other projects: two Seeed XIAO RP2350 boards (one A3 stepping), a Raspberry Pi Pico 2 (SC1632) coming for logic-analyzer and debug-probe duty, and plenty of ESP32-C3/C5/C6/S3 boards.

## Where things live

- **This repo:** https://github.com/rusk2ua/portable-dish-pointer, cloned on Rus's Mac at `~/dev/Claude/portable-dish-pointer`.
- **Datasheets:** `datasheets/` (git-ignored). Key numbers are extracted into [datasheet-notes.md](datasheet-notes.md).
- **Whiteboards:** [elevation sensor options](https://claude.ai/artifact/VN9yxQyBrgWCx5HJVbLaP1), [cross-project summary](https://claude.ai/artifact/BgH3DMVCazogvBniXcaRV3).
- **Related repos:** [remkey](https://github.com/rusk2ua/remkey) (remtlm, source of the elevation math and calibration approach), [portable-10ghz-eme](https://github.com/rusk2ua/portable-10ghz-eme), [rp2350-project-ideas](https://github.com/rusk2ua/rp2350-project-ideas).
