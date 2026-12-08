# Changelog

## Unreleased

- Elevation sensor identified: the ADXL355 (I2C) used in remtlm. Design notes cover its address/ID, the roll-independent elevation math and calibration to port from remtlm, mounting near the pan axis to keep slew acceleration out of the reading, and holding elevation during fast slews.

## 2026.12.08

- Project created: requirements, decisions and phase plan in CLAUDE.md.
- Design notes (UM982 heading + BNO085 gyro fusion, sun-noise calibration, mounting, power, CoreS3 SE display).
- Datasheet notes from UM982 manual/brief, simpleRTK3B Compass, BNO08x and the u-blox moving-base app note.
- Draft BOM and reference list.
