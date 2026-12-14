# Changelog

## 2026.12.13h

- Firmware: GNSS layer with drivers for both heading receivers, picked per PlatformIO environment (`cores3se-lg580p`, `cores3se-um982`). Same wiring for both.
  - LG580P: `PQTMTAR` heading, pitch, baseline and quality, with `HDT`/`THS` as a fallback; setup with `PQTMCFGFIXRATE`, `PQTMCFGBLD` and `PQTMCFGMSGRATE`.
  - UM982: `UNIHEADINGA` with its CRC-32 checked; setup with `UNLOG`, `CONFIG HEADING` and log rates.
  - Shared: NMEA framing and checksum, GGA/RMC position and date, and a setup sequencer with ack, timeout and retry.
- Host tests (`pio test -e native`, 33 tests) and a GitHub Actions workflow that runs them and builds both firmware variants.
- CoreS3 SE bench screen for Phase 1: heading, fix quality, baseline, pitch, satellites, measured rate, position, UTC, PPS.
- Docs: design, datasheet notes (Unicore command reference, LG580P), references and CLAUDE.md now cover both receivers.

## 2026.12.13g

- Second GNSS option, kept beside the UM982 work (which is unchanged): the SparkFun GPS-28019 (Quectel LG580P quad-band heading breakout).
- Prototype: hardware/prototype-lg580p/, drawn by `make_proto.py --variant lg580p`. Only the GNSS hookup (rows 25-30) differs: a 5-wire harness from the SparkFun PTH pins (5V, GND, TX2, RX2, PPS). The UM982 drawing is byte-identical; new tests pin both variants.
- PCB: hardware/pcb-lg580p/, KiCad 10, 100 x 90 mm. The SparkFun board plugs into 1x9 and 1x10 female sockets on 11 mm standoffs; positions from SparkFun's KiCad file. ERC 0/0, DRC 0, 0 unconnected, parity clean. Its 3V3/SDA/SCL pins are left unconnected. Same cable pinout to the CoreS3 SE.
- Not done: LG580P firmware support (config and heading-message parser).

## 2026.12.13f

- Sensor-head PCB Rev A in KiCad 10 (hardware/pcb/): schematic and board generated from one parts table (gen/design.py), the board built from the schematic's netlist, routed by a scripted maze router, GND pours on both layers. 100 × 90 mm, all through-hole. ERC 0, DRC 0 (all severities), 0 unconnected, 0 schematic-parity issues.
- Outputs: JLCPCB Gerber/drill zip, schematic PDF, full-size Letter print with 100 mm scale bar, top/bottom renders, BOM. I2C expansion pads J4 with DNP pull-ups R4/R5.

## 2026.12.13e

- Sensor-head prototype on an ElectroCookie half-size board: hole-by-hole drawing, net check and build notes in hardware/prototype/ (same style as the remtlm prototype drawings).
- Decisions: simpleRTK3B Compass plugs in as an Uno shield on the PCB (beside the prototype board for now); Phoenix 1729128 power terminal; SB540 Schottky reverse-polarity protection; MCP1700 3.3 V LDO; IIS2ICLX at 0x6A; Cat6 cable (T568B) to an M5Stack Proto module on the CoreS3 SE's M5-Bus; GY-BNO08X modules (Rus's) instead of the Adafruit breakout.

## 2026.12.13d

- PCB toolchain decided: KiCad, JLCPCB fabrication, hand assembly by Rus. CLAUDE.md and hardware/README.md updated with the parts and design rules that follow from it.

## 2026.12.13c

- Packaged as a standalone project: docs/project-history.md (decision log, rejected alternatives, parts status) and docs/claude-project-setup.md (Claude desktop Project instructions and files).
- CLAUDE.md: Phase 6 sensor-head PCB, plus open question on PCB tool and fab.
- BOM: Digi-Key order status, buck module choice.

## 2026.12.13b

- IIS2ICLX datasheet notes (DS13005 Rev 7): I2C addresses 0x6A/0x6B, WHO_AM_I 0x6B, required DEVICE_CONF init, full-scale codes and sensitivities, output and temperature registers.
- Design: ±1 g full scale (±0.5 g stops at 30°), wiring per datasheet (CS high, SA0 strap, external pull-ups, INT1 not pulled up), init sequence, and a small hand-written driver.

## 2026.12.13

- Elevation sensor is now the ST IIS2ICLX (STEVAL-MKI209V1K, I2C), delivered 2026-12-13. Lower temperature drift than the ADXL355 at a fraction of the cost. Design notes cover orientation and math, full scale, wiring, calibration, and the ADXL345 as a bench stand-in only.
- Earlier unreleased note, kept for history:

- Elevation sensor identified: the ADXL355 (I2C) used in remtlm. Design notes cover its address/ID, the roll-independent elevation math and calibration to port from remtlm, mounting near the pan axis to keep slew acceleration out of the reading, and holding elevation during fast slews.

## 2026.12.08

- Project created: requirements, decisions and phase plan in CLAUDE.md.
- Design notes (UM982 heading + BNO085 gyro fusion, sun-noise calibration, mounting, power, CoreS3 SE display).
- Datasheet notes from UM982 manual/brief, simpleRTK3B Compass, BNO08x and the u-blox moving-base app note.
- Draft BOM and reference list.
