# portable-dish-pointer

Real-time true-north **azimuth** and **elevation** readout for a hand-pointed portable 10/24 GHz microwave dish. It uses dual-antenna GNSS heading (Unicore UM982 or Quectel LG580P, chosen at build time), a BNO085 gyro for smooth fast slewing, and an M5Stack CoreS3 SE as the display.

**Version:** 2026.12.13h
**Status:** concept / design. No hardware purchased or tested yet.

## Goals

- ≤ 0.5° azimuth resolution and accuracy, true north, no magnetometer
- Smooth readout while slewing by hand at 20–30°/s
- Works at night and in rain, stays locked all session
- Large display; elevation shown with a calibrated offset for the offset-fed dish
- One-button calibration by peaking on sun noise

## How it works (short version)

Two identical helical GNSS antennas sit at the ends of the ~0.9 m platform board, feeding one dual-antenna heading receiver: a Unicore UM982 (ArduSimple simpleRTK3B Compass) or a Quectel LG580P (SparkFun GPS-28019). The firmware supports both. The receiver computes the baseline heading from carrier phase (about 0.1–0.15° RMS, up to 20 Hz). A BNO085 gyro on the board fills in between GNSS updates at 100 Hz, and the GNSS heading keeps correcting the gyro's drift. The CoreS3 SE shows big AZ/EL digits and a health line.

Details: [docs/design.md](docs/design.md) · Datasheet notes: [docs/datasheet-notes.md](docs/datasheet-notes.md) · BOM: [docs/bom.md](docs/bom.md) · References: [docs/references.md](docs/references.md)

## Repo layout

| Folder | Contents |
|---|---|
| `docs/` | Design, datasheet notes, BOM, references |
| `firmware/` | ESP32-S3 (CoreS3 SE) firmware (PlatformIO). So far: the GNSS layer with LG580P and UM982 drivers, host tests, and a bench status screen. See [firmware/README.md](firmware/README.md) |
| `tools/` | Python bench and test tools, coming in Phase 1 |
| `hardware/` | Sensor-head PCB (KiCad 10) and prototype drawings, each in two GNSS options: UM982 (primary) and SparkFun LG580P (alternate) |
| `datasheets/` | Local vendor PDFs, **git-ignored** (see docs/references.md) |

## What has and hasn't been tested

Nothing has been built or tested. All performance numbers are vendor specs, not measurements.

The Rev A sensor-head PCB design passes KiCad's ERC and DRC (including schematic parity), but it hasn't been ordered, fit-checked on paper or built. See [hardware/pcb/README.md](hardware/pcb/README.md). The LG580P alternate (hardware/pcb-lg580p/, hardware/prototype-lg580p/) is in the same state.

The firmware's GNSS layer (LG580P and UM982 drivers) passes its host-side unit tests, which use example sentences from the Quectel and Unicore manuals plus synthetic ones built to the same layouts. It has **not** run against either receiver. The CoreS3 SE bench app is built by CI but hasn't been run on the device. See [firmware/README.md](firmware/README.md).

## License

MIT. See [LICENSE](LICENSE).
