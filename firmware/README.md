# Firmware (M5Stack CoreS3 SE, ESP32-S3)

PlatformIO project, Arduino framework, M5Unified for the display.

## What's here so far

- **`lib/gnss/`**: the GNSS layer. Pure C++ with no Arduino dependencies, so it's unit-tested on the Mac.
  - `gnss_receiver.h`: the one interface the app uses. Feed it UART bytes, call `poll()`, read `heading()` and `position()`.
  - `lg580p.*`: Quectel LG580P driver (SparkFun GPS-28019).
  - `um982.*`: Unicore UM982 driver (ArduSimple simpleRTK3B Compass).
  - `nmea_std.*`: GGA, RMC, HDT, THS (shared).
  - `gnss_text.*`: sentence framing, NMEA checksum, Unicore CRC-32, field parsing.
  - `command_sequencer.*`: sends the setup commands one at a time, waits for each ack, retries on timeout.
- **`src/main.cpp`**: a Phase 1 bench screen. It configures the receiver and shows heading (green = fixed, yellow = float), baseline length, baseline pitch, accuracy, satellites, measured heading rate, position, UTC, PPS and line/checksum counters.
- **`test/`**: host tests (Unity), using example sentences from the Quectel and Unicore manuals plus synthetic ones built to the same layouts.

## Picking the receiver

Each receiver has its own build environment. Same wiring for both: GNSS TX → G18, G17 → GNSS RX, PPS → G10, 3.3 V UART. Antenna 1 goes to the rear antenna, antenna 2 to the front one.

| Receiver | Board | Environment | UART speed |
|---|---|---|---|
| Quectel LG580P | SparkFun GPS-28019 (UART2 on the PTH pins) | `cores3se-lg580p` (the default) | 460800 |
| Unicore UM982 | ArduSimple simpleRTK3B Compass | `cores3se-um982` | 115200 |

Settings live in `platformio.ini` under `[esp32_common]`:

- `GNSS_BASELINE_M`: the measured antenna separation in metres. Leave it at 0 until you've measured it; both receivers then work it out themselves.
- `GNSS_RATE_HZ`: heading rate, 20 by default (the most either receiver does).
- `GNSS_SAVE_CONFIG`: 1 also saves the setup in the receiver's flash. Try it if the LG580P stays at 10 Hz after setup, since Quectel says a save and restart may be needed for settings to take effect.
- `GNSS_ECHO`: 1 copies every sentence (and every command sent, marked `>>`) to the USB serial monitor.

## Commands (zsh, on the Mac)

Run the host tests:

```
cd ~/dev/Claude/portable-dish-pointer/firmware
pio test -e native
```

Build and flash for the LG580P, then watch the serial output:

```
cd ~/dev/Claude/portable-dish-pointer/firmware
pio run -e cores3se-lg580p -t upload
pio device monitor
```

For the UM982, use `-e cores3se-um982` instead.

## What has and hasn't been tested

- **Tested:** the parsers, checksums, config command lists and ack handling, on the host. The test sentences include the manuals' own examples (Quectel `PQTMTAR`, `HDT`, `THS`, `GGA`, `RMC` and command examples; the Unicore `UNIHEADINGA` example, whose CRC our code reproduces).
- **Built, not run:** the CoreS3 SE app is compiled by the GitHub Actions workflow (`.github/workflows/firmware.yml`) for both receivers. It hasn't run on the device.
- **Not tested at all:** anything against a real LG580P or UM982. Things to check on the bench:
  1. Every setup command gets acked (the top line shows `config OK`).
  2. The LG580P heading rate really reaches 20 Hz without a save and restart.
  3. The UM982 ack format matches `$command,<command>,response: OK` on this firmware version.
  4. The heading direction: point the board at a known bearing and check that it isn't reversed (antenna 1 must be the rear one).
