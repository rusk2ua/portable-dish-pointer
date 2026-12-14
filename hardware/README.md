# Hardware

KiCad project for the sensor-head PCB (Phase 6), fabricated at JLCPCB and hand-assembled. Wiring and mounting drawings also go here.

- Use JLCPCB's 2-layer capabilities as the KiCad DRC rules.
- Hand-solderable parts only: 0805 or larger passives; modules (BNO085 breakout, STEVAL-MKI209V1K) on 0.1" headers/sockets.
- Include the standard I2C expansion pad group (SDA, SCL, VCC, GND on 0.1" pitch, pull-up footprints, DNP if pull-ups exist elsewhere).
- Fab outputs: Gerbers and drill files only (no assembly BOM/CPL).

## Sensor-head PCB, Rev A

The KiCad 10 project, fab files and build notes are in [`pcb/`](pcb/README.md). Rebuild everything with `pcb/build.sh`.

## Two GNSS options

Each build comes in two versions that differ only in the GNSS heading receiver. Everything else (power, BNO085, IIS2ICLX, the Cat6 cable and its CoreS3 SE pins) is the same.

| Option | Receiver | Prototype | PCB |
|---|---|---|---|
| UM982 (primary) | ArduSimple simpleRTK3B Compass, plugged in as an Uno shield | [`prototype/`](prototype/README.md) | [`pcb/`](pcb/README.md) |
| LG580P (alternate) | SparkFun GPS-28019, plugged into two 0.1" header rows on 11 mm standoffs | [`prototype-lg580p/`](prototype-lg580p/README.md) | [`pcb-lg580p/`](pcb-lg580p/README.md) |

## Prototype

The hand-wired prototype of the same circuit, on an ElectroCookie half-size board, is in [`prototype/`](prototype/README.md): a hole-by-hole drawing, the cable pinout to the CoreS3 SE, and the build checks.
