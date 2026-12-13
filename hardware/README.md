# Hardware

KiCad project for the sensor-head PCB (Phase 6), fabricated at JLCPCB and hand-assembled. Wiring and mounting drawings also go here.

- Use JLCPCB's 2-layer capabilities as the KiCad DRC rules.
- Hand-solderable parts only: 0805 or larger passives; modules (BNO085 breakout, STEVAL-MKI209V1K) on 0.1" headers/sockets.
- Include the standard I2C expansion pad group (SDA, SCL, VCC, GND on 0.1" pitch, pull-up footprints, DNP if pull-ups exist elsewhere).
- Fab outputs: Gerbers and drill files only (no assembly BOM/CPL).

## Sensor-head PCB, Rev A

The KiCad 10 project, fab files and build notes are in [`pcb/`](pcb/README.md). Rebuild everything with `pcb/build.sh`.

## Prototype

The hand-wired prototype of the same circuit, on an ElectroCookie half-size board, is in [`prototype/`](prototype/README.md): a hole-by-hole drawing, the cable pinout to the CoreS3 SE, and the build checks.
