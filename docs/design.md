# Design notes

Status: **concept / pre-purchase.** Nothing here has been built or tested yet.

## Block diagram

```
 PLATFORM BOARD (~0.9 m)                                   DISPLAY (anywhere)
 ┌────────────────────────────────────────────┐            ┌──────────────────────┐
 │ [Helical ANT1]                [Helical ANT2]│            │ M5Stack CoreS3 SE    │
 │   (rear, master)               (front, slave)│            │  ESP32-S3            │
 │        \                         /           │            │  2.0" 320x240 IPS    │
 │         ── GNSS heading board ───  UART ─────┼── cable ──▶│  UART1 ◀ GNSS        │
 │             BNO085 (UART-RVC)       UART ────┼── cable ──▶│  UART2 ◀ BNO085      │
 │             IIS2ICLX (elevation)   I2C ──────┼── cable ──▶│  I2C   ◀ IIS2ICLX    │
 │             5 V buck ◀ 13 V LiFePO4  5 V ────┼── cable ──▶│  5 V in              │
 └────────────────────────────────────────────┘            └──────────────────────┘
```

Since the CoreS3 SE has no IMU, the display doesn't need to be rigidly mounted to the platform. Every sensor that has to move with the dish is on the board.

## Heading: dual-antenna RTK (UM982 or LG580P)

Two receivers are supported, picked per firmware build (see [firmware/README.md](../firmware/README.md)): the **Unicore UM982** on the ArduSimple simpleRTK3B Compass, and the **Quectel LG580P** on the SparkFun GPS-28019. Both report heading as true north to the ANT1 → ANT2 baseline, both run heading at up to 20 Hz, and both wire to the CoreS3 SE the same way. The notes below that name the UM982 were written for it first; LG580P differences are called out.


- **Antenna order:** the baseline runs rear → front along the board centerline, parallel to the dish boresight. Master (ANT1) is at the rear and slave (ANT2) at the front (on the SparkFun LG580P board, `Antenna-1` rear and `Antenna-2` front), so the reported heading is the direction the dish points.
- **Accuracy:** 0.1° RMS per 1 m baseline (Unicore). ArduSimple says 0.14° at 1 m. At ~0.9 m, expect roughly 0.12–0.16° RMS, well within R1.
- **Rate:** RTK + attitude up to 20 Hz (ArduSimple). ArduSimple also lists "Standalone, SBAS, GNSS + attitude: up to 50 Hz". **Test whether heading-only mode, with no base corrections, runs above 20 Hz.** That's our use case.
- **Startup:** cold start < 30–35 s, heading initialization < 5 s typical. It stays locked if kept powered (R4).
- **Health checks to show on screen:** heading solution status (none / float / fixed); satellites used; **measured baseline length vs. configured length** (a mismatch of more than ~1 cm means don't trust the heading); age of the last heading.
- **Output messages and setup (as coded in `firmware/lib/gnss/`, checked against the vendor manuals):**
  - **UM982:** `UNIHEADINGA` (solution status, position type, baseline length, heading, pitch, their standard deviations, satellites; the log header also gives GPS time and the receiver's output delay). Setup on the port it's wired to: `UNLOG`, `CONFIG HEADING FIXLENGTH`, optional `CONFIG HEADING LENGTH <cm> <tolerance cm>`, `GPGGA 1`, `GPRMC 1`, `UNIHEADINGA 0.05` (rates are periods in seconds). Fixed = position type `NARROW_INT`/`WIDE_INT`/`L1_INT`. Every log is CRC-32 checked.
  - **LG580P:** `$PQTMTAR` (quality 4 = fixed, 5 = float; baseline length, pitch, roll, heading, accuracy estimates, satellites used). Setup: `PQTMCFGFIXRATE,W,50` (20 Hz), `PQTMCFGBLD,W,<m>` (0 = auto), `PQTMCFGMSGRATE,W,PQTMTAR,1,1`, GGA and RMC once a second, HDT/THS/GSV/GSA/VTG/GLL off. Quectel says to save and restart after changing settings to be sure they take effect, so **check on the bench that the fix rate really goes to 20 Hz without a save** (the screen shows the measured rate). `HDT`/`THS` are parsed as a fallback but carry no fix status. Default UART speed is 460800 (UM982: 115200).

## Slew smoothing: BNO085 gyro + GNSS correction

20 Hz at 30°/s means 1.5° between GNSS epochs, plus some output latency. The display has to be driven by the gyro.

- **BNO085 in UART-RVC mode:** 115200 8N1. A 19-byte packet at 100 Hz, header `0xAAAA`, then index, yaw/pitch/roll in 0.01° units, then x/y/z acceleration in mg. Select the mode by strapping **PS1 = GND, PS0 = VDDIO**. UART modes need the external crystal/clock; the internal clock isn't accurate enough. RVC output is TX-only, so one wire to an ESP32 RX pin is enough.
- **Filter (complementary, with latency compensation):**
  1. Keep a ring buffer of the last ~1 s of gyro yaw with timestamps.
  2. When a GNSS heading arrives with a fixed solution, look up gyro yaw **at that GNSS epoch's time** (not "now"). Then `err = wrap(gnss_heading − gyro_yaw_at_epoch)`.
  3. `offset += k * err`, with k about 0.05–0.2 per epoch. Use a larger k when stationary and a smaller one during fast slew.
  4. Display `az = wrap(gyro_yaw_now + offset + az_cal)`.
  5. If GNSS drops out (tree, body blocking an antenna), keep showing gyro-propagated azimuth with a "HOLD" flag. Gyro drift is small over tens of seconds.
- **All of this is pure math in a host-testable module,** with pytest or PlatformIO native tests for angle wrap, epoch alignment, and convergence after a step.

## Elevation

- **Sensor:** **ST IIS2ICLX** 2-axis inclinometer on the **STEVAL-MKI209V1K** DIL24 adapter, on I2C at 3.3 V. Delivered 2026-12-13. The [elevation sensor comparison whiteboard](https://claude.ai/artifact/VN9yxQyBrgWCx5HJVbLaP1) shows why it was picked over the ADXL345, ADXL355 and SCL3300.
- **Why this part:** elevation accuracy is set mostly by how far the zero moves with temperature. ST specifies the IIS2ICLX at **< 0.075 mg/°C** (about 0.004°/°C), roughly half the ADXL355's ≤ 0.15 mg/°C and a tenth of the ADXL345's 0.4–0.8 mg/°C, with 15 µg/√Hz noise and a built-in temperature sensor for a one-time temperature fit. A 10 °C swing during a session should move elevation by about 0.04°.
- **Orientation and math:** mount it flat on the board with **X along the boresight**. Then `el_board = asin(a_x / g)`, and roll about the boresight doesn't change it. Y reads roll, which is useful as a level check. Sensitivity falls as cos(elevation): full at the horizon, half at 60°. For near-zenith EME work, mount it on edge in the boresight/vertical plane instead and use `atan2` of the two axes; that version *is* roll-sensitive.
- **Full scale:** **±1 g** (CTRL1_XL FS = `10`, 0.031 mg/LSB). ±0.5 g has twice the resolution but tops out at 30° of tilt, too little for EME.
- **Calibration (carry over remtlm's approach):** multi-point inclinometer calibration (one pair sets the zero, two or more also fix the scale) plus a one-time temperature coefficient fit from the sensor's own temperature channel. The sun-noise SUN CAL then sets the dish offset.
- **Mounting:** on its own small, stiff plate bolted to the board, not on a large PCB (a large PCB flexes as its temperature changes, and the sensor reads the flex as tilt). **Put it within 5–10 cm of the pan (vertical) axis.** Hand-slewing adds centripetal acceleration ω²r along the board: at 30°/s and r = 0.3 m that's about 8 mg, or roughly 0.5° of false elevation; at r = 5 cm it drops to about 1.4 mg (≈ 0.08°). Starting and stopping a slew adds tangential acceleration in the same way.
- **During slew:** average the samples, and when the BNO085 gyro shows the board turning faster than a few °/s, hold the last still reading (flagged on screen) rather than show slew-induced error.
- **Wiring (from datasheet DS13005):** I2C at up to 400 kHz. Tie **CS to 3.3 V** (I2C mode). **Strap SA0**, which has no default pull-up: GND gives address `0x6A`, 3.3 V gives `0x6B`. **SDA and SCL need external pull-ups** (4.7 kΩ to 3.3 V) unless another device on the bus already has them. Leave INT1 unconnected (never pulled up). Check the STEVAL adapter schematic for anything already fitted.
- **Init sequence:** read WHO_AM_I (`0x0F`) and expect `0x6B`; write CTRL9_XL (`0x18`) = `0xE2` (DEVICE_CONF = 1, which the datasheet requires); CTRL3_C (`0x12`) with BDU set; CTRL1_XL (`0x10`) for ODR and ±1 g. Read X/Y from `0x28`–`0x2B` and temperature from `0x20`–`0x21`. Register details are in [datasheet-notes.md](datasheet-notes.md).
- **Driver:** a small hand-written I2C driver over Arduino `Wire` covers the few registers needed. ST's platform-independent C driver is the fallback if the embedded features (FIFO, filters) are wanted later.
- **Bench stand-in:** an ADXL345 (on order) can stand in on the bench. It isn't accurate enough over temperature for field use.
- **Cross-checks:** BNO085 pitch (from the RVC packet), and the GNSS baseline pitch (UM982 `UNIHEADING`, ArduSimple: ~0.23° at 1 m; LG580P `PQTMTAR`, positive when ANT2 is higher).
- **Display:** `el = board_pitch + el_offset`. `el_offset` is the offset dish's fixed boresight angle relative to the board, stored in NVS.

## Calibration (sun noise)

1. Point at the sun and peak 10 GHz sun noise by ear/meter on the IC-705.
2. Press **SUN CAL**. Firmware computes the sun's true az/el from the GNSS receiver's position (GGA) plus date and time (RMC) (NOAA/SPA-class algorithm, < 0.05° error), then stores `az_cal = sun_az − measured_az` and `el_offset = sun_el − board_pitch`.
3. Offsets persist across power cycles. A **manual entry** screen covers the case of no sun: a known beacon or landmark bearing.
4. The 10 and 24 GHz bands share the dish and feed with no squint, so one calibration covers both.

## Antenna mounting

- Two **identical helical** antennas, same orientation, same height. Put them on short masts so their phase centers sit **above the dish rim and feed**, which reduces multipath and shadowing (u-blox app note §2.1.2).
- **Terrestrial use (low elevation):** antennas at the two ends of the board are fine.
- **High-elevation use (EME):** when the board tilts steeply, the antennas tilt too and the slave antenna sees less sky. The better option is a crossbar on the part of the mount that **pans but doesn't tilt**. That keeps the baseline level, makes heading equal to azimuth, and leaves elevation entirely to the tilt sensor. The baseline is then set by the crossbar length.
- Cable runs from each antenna should be equal and short. The UM982 wants 18–36 dB total antenna gain (30 dB typical), which most active helicals provide.

## Display (CoreS3 SE)

- **Main screen:** azimuth as very large digits (`AZ 123.4`), elevation below it (`EL 2.6`), and a status line: `FIX 12sv BL 0.912m ✓` / `HOLD 4s` / `NO HDG`.
- **Night mode:** red-on-black at low backlight, toggled by touch.
- **Touch actions:** SUN CAL, manual offset entry, NIGHT, and a status/details page.
- **Rain:** the CoreS3 SE isn't weatherproof, so plan a clear-front enclosure.

## Power

- 13 V LiFePO4 → 5 V buck (≥ 2 A) → UM982 board (5 V input on the ArduSimple board), CoreS3 SE, BNO085 breakout (3.3 V regulator on the breakout), IIS2ICLX STEVAL adapter (1.71–3.6 V; feed it 3.3 V, since the adapter has no regulator).
- UM982 module: 3.0–3.6 V, ≤ 50 mV ripple, ~180 mA typical / 300 mA max, ~600 mW. Antenna bias on a separate rail from module VCC (UM982 manual §3.2).
- Don't power the GNSS board from the CoreS3 SE Grove port. Its output is limited (680 mA on USB, 940 mA on battery), and noise is better kept on a separate supply.

## CoreS3 SE interface notes (verify against the M5Stack pinmap)

- The ESP32-S3 has three hardware UARTs with flexible pin mapping. Use UART1 for the GNSS receiver (TX+RX, since commands go to it; GNSS TX → G18, G17 → GNSS RX, PPS → G10) and UART2 for the BNO085 (RX only).
- Port A (Grove) is the external I2C port. Candidate UART pins come from the M5-Bus header. **Confirm free GPIOs on the CoreS3 SE pinmap before wiring.** The internal I2C bus carries the AXP2101, touch, RTC and IO expander.
