# Hardware

KiCad project for the sensor-head PCB (Phase 6), fabricated at JLCPCB and hand-assembled. Wiring and mounting drawings also go here.

- Use JLCPCB's 2-layer capabilities as the KiCad DRC rules.
- Hand-solderable parts only: 0805 or larger passives; modules (BNO085 breakout, STEVAL-MKI209V1K) on 0.1" headers/sockets.
- Include the standard I2C expansion pad group (SDA, SCL, VCC, GND on 0.1" pitch, pull-up footprints, DNP if pull-ups exist elsewhere).
- Fab outputs: Gerbers and drill files only (no assembly BOM/CPL).
