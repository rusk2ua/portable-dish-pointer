# CLAUDE.md: portable-dish-pointer

Instructions and context for Claude Code working in this repo. This is a standalone project. It was split off from the RP2350 planning in [rp2350-project-ideas](https://github.com/rusk2ua/rp2350-project-ideas), but it does not depend on that repo.

## What this project is

A real-time **azimuth and elevation readout** for Rus's (K2UA) portable 10/24 GHz microwave station. The dish is a single dual-band 10/24 GHz offset dish with a shared feed (no squint between bands), permanently mounted on a ~36" (~0.9 m) wooden platform board on a tripod head and turned by hand.

### Requirements (from Rus)

| # | Requirement |
|---|---|
| R1 | Absolute (true-north) azimuth, ≤ 0.5° resolution and accuracy goal |
| R2 | Fast updates while hand-slewing at 20–30°/s, with no visible lag or jumps |
| R3 | Works at night and in rain; quick to come up after setup |
| R4 | Holds accuracy for the whole operating session (GNSS kept powered the entire time) |
| R5 | Large, readable display |
| R6 | Elevation readout = platform tilt + a fixed, user-calibrated offset for the offset-fed dish |
| R7 | Fixture mounts to the platform board; nothing that needs re-surveying each setup |

### Decisions made so far

- **Heading source:** one dual-antenna RTK heading receiver (one antenna at each end of the board). Two are supported side by side, and the firmware picks one per PlatformIO environment: the **Unicore UM982** and the **Quectel LG580P**. Rus wants both kept working (he may switch back to the UM982 if prices drop). Two ordinary GPS modules cannot do this (meter-level errors), and two u-blox ZED-F9Ps in moving-base mode are capped at 5 Hz, which is too slow for R2.
- **Boards:** ArduSimple simpleRTK3B Compass (UM982; Holybro H-RTK UM982 or a generic UM982 board are acceptable alternates) or SparkFun GPS-28019 (LG580P). Same CoreS3 SE wiring for both: GNSS TX to G18, RX from G17, PPS to G10, 3.3 V UART. Firmware drivers: `firmware/lib/gnss/` (lg580p.*, um982.*).
- **Antennas:** two **identical multi-band (L1/L2/L5) helical** antennas. Helicals need no ground plane, which suits a short baseline (u-blox moving-base app note §2.1). Standard single-band GNSS antennas will not work with either receiver.
- **Slew smoothing:** a **BNO085 IMU in UART-RVC mode**, rigidly mounted to the platform board. Its gyro gives smooth motion between GNSS epochs, and the GNSS heading continuously corrects its drift (see docs/design.md). No magnetometer anywhere: the station's steel, PA and transverter make one useless.
- **Display and brain:** Rus's **M5Stack CoreS3 SE** (ESP32-S3, 2.0" 320×240 touch IPS). **The CoreS3 SE has no internal IMU** (unlike the CoreS3), so all sensing lives on the platform board and the display can be mounted wherever it's easiest to read: on the dish support facing the operator, or on a foot near the IC-705.
- **Elevation:** an **ST IIS2ICLX** 2-axis inclinometer on the STEVAL-MKI209V1K adapter board (I2C, 3.3 V), **on hand as of 2026-12-13**. Chosen for its very low zero drift with temperature (< 0.075 mg/°C, about 0.004°/°C), ultra-low noise (15 µg/√Hz) and built-in temperature sensor, at ~$33. Mount it flat with X along the boresight: elevation = asin(a_x / g), which roll doesn't affect. An ADXL345 (also on order) is a bench stand-in only. remtlm's ADXL355 approach (multi-point calibration, one-time temperature fit) carries over; its driver doesn't. The BNO085 pitch and the GNSS baseline pitch (UM982 UNIHEADING or LG580P PQTMTAR) are cross-checks.
- **Calibration:** azimuth and elevation offsets are set by **peaking on sun noise** at 10 GHz. The firmware computes the sun's az/el from the GNSS receiver's own position and time, and a "SUN CAL" action stores the offsets.
- **PCB:** **KiCad**, fabricated at **JLCPCB**, **assembled by hand by Rus** (as with remkey/remtlm and his EME rotator controller). So: hand-solderable parts (0805 passives or larger, SOIC/SOT/QFN only where unavoidable), modules on 0.1" headers where possible (BNO085 breakout, STEVAL-MKI209V1K DIL24 adapter in a socket rather than the bare LGA-16 IIS2ICLX), JLCPCB's 2-layer design rules in KiCad's DRC, and fab outputs (Gerbers, drill) only, with no JLCPCB assembly BOM/CPL needed.
- **Firmware:** Arduino framework on the ESP32-S3 (M5Unified / M5GFX for the display). PlatformIO or Arduino IDE; Rus uses both.

### Open questions (ask Rus before assuming)

1. Elevation sensor mounting: within 5–10 cm of the pan axis; full accuracy needed only when still or slewing slowly for peaking. The electrical side is settled: IIS2ICLX on I2C at `0x6A` (SA0 to GND), and the STEVAL adapter has no pull-ups, so the board supplies them (hardware/prototype/README.md).
2. Whether to add an optional wireless display link later (Phase 5). The link is wired: Cat6 to an M5Stack Proto module on the CoreS3 SE.
3. EME use: if the platform tilts to high elevations, the antennas tilt with it. See "Antenna mounting" in docs/design.md about putting them on a part that pans but doesn't tilt.
4. Purchase choices: the UM982 board (primary) or the SparkFun GPS-28019 with the LG580P (alternate), and which helical antennas. The firmware has drivers for both receivers; neither has been tested on hardware.
5. Enclosure and rain protection for the CoreS3 SE (it isn't weatherproof).

Why each decision was made, what it beat, and current parts status: [docs/project-history.md](docs/project-history.md). Setting this up as a Claude desktop Project: [docs/claude-project-setup.md](docs/claude-project-setup.md).

## Station context that matters here

- The portable station uses an **ICOM IC-705** as the IF radio. The 10/24 GHz system is narrowband CW/digital weak-signal.
- Rus also operates **902–903, 2304–2305 and 5760–5761 MHz** weak-signal. Keep any added RF (Wi-Fi, ESP-NOW, BLE) low-power and out of those segments, and keep digital noise off the IF.
- Power in the field is a **13 V LiFePO4** battery. Plan a 5 V buck; the UM982 needs a clean 3.3 V (≤ 50 mV ripple) and recommends its antenna bias on a separate rail.
- A related repo is [portable-10ghz-eme](https://github.com/rusk2ua/portable-10ghz-eme) (76 cm dish for 10 GHz EME). Cross-link it, but don't merge projects.

## Repo conventions

- **Git identity on every commit:** `Rus Healy, K2UA <7871082+rusk2ua@users.noreply.github.com>` for author AND committer. Never use his personal email; pushes that expose it are blocked.
- **Example callsign in public docs/code: K2XYZ**, never K2UA. Secrets/credentials only via environment variables.
- **Versioning:** date-based `YYYY.MM.DD` (suffix `b`, `c` for same-day releases). Update CHANGELOG.md with each release.
- **License:** MIT, "Copyright (c) 2026 Rus Healy, K2UA".
- **Layout:** `docs/` (design, notes), `firmware/` (ESP32-S3 code), `tools/` (Python bench/test scripts), `hardware/` (wiring, mounting drawings), `datasheets/` (local PDFs, **git-ignored; never commit vendor PDFs**, link them in docs/references.md instead).
- **README must keep an honest "What has and hasn't been tested" section.** Don't overclaim.
- **Every bug fix ships with a test** that pins the corrected behavior. Pure logic (fusion filter, sun position, angle wrap, offset math, parsers) lives in host-testable modules with pytest or PlatformIO native tests.
- **Mac commands:** Rus uses zsh. No trailing `# comments` on pasted command lines. His working folder is `~/dev/Claude/`, so this repo lives at `~/dev/Claude/portable-dish-pointer`. Put `cd` on its own line.
- **Any custom PCB with a microcontroller gets the I2C expansion pad group:** SDA, SCL, VCC, GND on 0.1" pitch, plus pull-up footprints (DNP if pull-ups exist elsewhere on the bus).

## Phase plan

1. **Bench GNSS:** UM982 or LG580P board + two antennas on a fixed baseline. Configure 20 Hz heading output, log over USB to the Mac with a Python tool, and verify heading noise and the measured baseline length.
2. **Bench IMU:** BNO085 in UART-RVC mode into the CoreS3 SE. Parse the 100 Hz packets and display yaw.
3. **Fusion + display:** GNSS heading corrects gyro yaw with latency compensation. Big az/el readout and status line.
4. **Platform install:** mount the antennas, IMU and elevation sensor; first field test; sun calibration.
5. **Polish:** night (red) mode, stored offsets, optional moon position for EME, an optional wireless display link.
6. **Sensor-head PCB:** one carrier PCB that replaces the hand wiring on the platform board. Rev A is designed in `hardware/pcb/` (with an LG580P variant in `hardware/pcb-lg580p/`) and passes ERC and DRC, but it hasn't been ordered or built; prove the prototype first. It holds the GNSS board (UM982 or LG580P), the BNO085 module, the IIS2ICLX (STEVAL DIL24 adapter in a socket, since the bare LGA-16 isn't practical to hand-solder), the 13 V → 5 V buck with input/output filtering, the cable connector to the CoreS3 SE, and the standard I2C expansion pad group. Mount the IIS2ICLX within 5–10 cm of the pan axis and keep the board stiff.
