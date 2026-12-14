# Datasheet notes

Key facts pulled from the vendor PDFs in `datasheets/` (local only, git-ignored). Section and page references are to the versions listed in [references.md](references.md). Re-check the source before relying on a number in a design.

## Unicore UM982 (User Manual R1.7, Product Brief)

| Item | Value |
|---|---|
| Function | All-constellation, multi-frequency RTK positioning + dual-antenna heading; rover or base |
| Antenna inputs | ANT1_IN = master, ANT2_IN = slave |
| Heading accuracy (RMS) | 0.1° / 1 m baseline |
| Update rate | 20 Hz positioning & heading; 20 Hz raw observations |
| Initialization | < 5 s typical, > 99.9 % reliability |
| Cold start (TTFF) | < 30 s |
| Supply | VCC 3.0–3.6 V (3.3 V typ), max ripple 50 mV |
| Current / power | 180 mA typ, 300 mA max; ~600 mW (measured at dual-antenna 10 Hz PVT + RTK + heading) |
| Interfaces | 3× UART (I2C, SPI, CAN reserved/not supported) plus PPS and EVENT |
| Data formats | NMEA-0183, Unicore binary/ASCII, RTCM 3.x |
| Antenna gain needed | 18–36 dB total at input (30 dB typ) |
| Antenna feed | External antenna bias supply recommended, on a **separate rail from VCC** (§3.2) |
| Operating temp | −40 to +85 °C |

## ArduSimple simpleRTK3B Compass (AS-RTK3B-UM982-L125-NH-00, datasheet 2026-07-13)

| Item | Value |
|---|---|
| Heading accuracy | 0.14° at 1 m separation; 0.03° at 5 m |
| Update rate | Default 1 Hz. Standalone/SBAS GNSS + attitude up to 50 Hz; RTK + attitude up to 20 Hz |
| Start-up | Cold < 35 s, warm < 10 s, re-acquisition 1 s |
| Interfaces | USB, UART, XBee socket, timepulse, event |
| Antennas | **Not included; needs 2 multi-band (L1/L2/E5b) antennas.** A standard GNSS antenna gives poor performance. |
| Docs | User guide, the "how to configure Unicore UM980/981/982" tutorial, and a STEP model (links in references.md) |

## Unicore N4 Commands and Logs Reference (V2 R1.1)

| Item | Value | Where |
|---|---|---|
| Heading definition | True north to the ANT1 (master) → ANT2 (slave) baseline, clockwise. Heading is on by default | 1.3 |
| Command syntax | Abbreviated ASCII, no checksum, e.g. `GPGGA 1`, `GPGGA COM2 1`. No port = the port the command came in on. Rate is the output **period** in seconds (0.05 = 20 Hz) | 1, 7 |
| Heading config | `CONFIG HEADING FIXLENGTH` (default) / `VARIABLELENGTH` / `STATIC` / `LOWDYNAMIC`; `CONFIG HEADING LENGTH <cm> <tolerance cm>` | 4.8 |
| `UNIHEADINGA` | `#UNIHEADINGA,<header>;sol stat,pos type,length,heading,pitch,reserved,hdgstddev,ptchstddev,stn id,#SVs,#solnSVs,#obs,#multi,reserved,ext sol stat,2 sig masks*crc` | 7.3.46 |
| ASCII header | name, CPU idle, time ref, time status, GPS week, ms of week, reserved, version, leap seconds, output delay (ms) | Table 7-49 |
| CRC | 32-bit, table polynomial 0xEDB88320, initial 0, no final XOR, over everything between `#` and `*` | 7.3, Appendix 1 |
| Stop output | `UNLOG` (all, this port), `UNLOG GPGGA` | 8.1 |
| Save | `SAVECONFIG`; `FRESET` clears NVM and resets the baud rate to 115200 | 8.2, 8.4 |
| Command acks | `$command,<command>,response: OK*hh` (from SparkFun's Unicore library; not shown in the reference book) | — |

## Quectel LG580P (03) (SparkFun GPS-28019)

From the module specification v1.0, protocol specification v1.1, dual-antenna heading application note v1.0 and SparkFun's hookup guide. Links in [references.md](references.md).

| Item | Value | Where |
|---|---|---|
| Function | Quad-band RTK + dual-antenna heading | Module spec |
| Heading accuracy | 0.1° (module spec, conditions in its footnote) | Module spec |
| Update rate | Default 10 Hz, max 20 Hz | Module spec |
| Baseline | 0–5 m. Heading = true north to the ANT1 → ANT2 baseline; pitch + when ANT2 is higher. ENU origin at antenna 1 (RF_IN1) | Heading app note 1, 3 |
| UARTs | Three. Default 460800 8N1. SparkFun board: UART1 on USB-C (CH342), **UART2 on the PTH pins** (what we wire), UART3 on the JST-GH | Hookup guide |
| `PQTMTAR` | `$PQTMTAR,1,time,quality,,length,pitch,roll,heading,acc_pitch,acc_roll,acc_heading,usedSV`. Quality 4 = fixed heading, 5 = float | Protocol 2.3.42 |
| `HDT`, `THS` | Standard true heading; LG580P only | Protocol 2.2.11–12 |
| `PQTMCFGFIXRATE,W,<ms>` | Fix interval. 10 Hz default in rover mode | Protocol 2.3.28 |
| `PQTMCFGBLD,W,<m>` | Baseline distance, 0–5 m, 0 = computed by the module | Protocol 2.3.43 |
| `PQTMCFGMSGRATE,W,<msg>,<N>[,<ver>]` | Output once every N fixes; PQTM messages need the version field | Protocol 2.3.15 |
| Acks | `$<cmd>,OK*hh` or `$<cmd>,ERROR,<code>*hh` (1 invalid parameter, 2 failed, 3 unsupported) | Protocol 2.3, Table 5 |
| Saving | `PQTMSAVEPAR`, then restart, "to ensure that all configurations take effect" | Protocol 2.3 note |

## CEVA BNO08x (BNO080/BNO085 datasheet v1.17)

| Item | Value |
|---|---|
| UART-RVC mode | Selected by PS1 = GND, PS0 = VDDIO. 115200 8N1, TX-only, **100 Hz** |
| RVC packet | 19 bytes: `0xAAAA` header, index (0–255), yaw/pitch/roll as int16 in 0.01° units, x/y/z accel in mg, 2 reserved/MI-MR bytes (BNO086), reserved, checksum |
| Yaw | ±180°, relative to power-on (not north-referenced), which is why GNSS corrects it |
| Clock | UART modes require the external crystal/clock; the internal oscillator isn't accurate enough |
| Game Rotation Vector | Accel + gyro only, no magnetometer. The right choice in a distorted magnetic field (SH-2 mode, if we move off RVC later) |
| Gyro rotation vector | Up to 1 kHz (SH-2 mode); an option if RVC's 100 Hz ever proves too slow |
| Supply | VDD 2.4–3.6 V, VDDIO 1.7–3.6 V (VDD must come up first) |
| BOOTN | Pull high via 10 kΩ; bring it to a GPIO if firmware updates (DFU) are wanted |

## ST IIS2ICLX (datasheet DS13005 Rev 7, Aug 2022)

Local file: `datasheets/DS_iis2iclx.pdf`. Elevation sensor, on the STEVAL-MKI209V1K adapter.

| Item | Value | Where |
|---|---|---|
| Axes / full scale | 2-axis (X, Y); ±0.5, ±1, ±2, ±3 g | Table 2 |
| Sensitivity | 0.015 / 0.031 / 0.061 / 0.122 mg/LSB at ±0.5 / ±1 / ±2 / ±3 g (±2 %) | Table 2 |
| Noise / temp drift | 15 µg/√Hz; < 0.075 mg/°C zero drift | Features |
| Supply | 1.71–3.6 V; 0.42 mA at full performance; 3 µA in power-down | Features, p. 10 |
| I2C address | `0x6A` (SA0 to GND) or `0x6B` (SA0 to VDD). SA0 has **no internal pull-up by default**, so strap it | §5.2.1, Table 10 |
| I2C bus | Standard and fast mode (400 kHz). **SDA and SCL need external pull-ups to Vdd_IO** | §5.2 |
| Mode select | CS high = I2C enabled (CS has an internal pull-up by default, disabled once DEVICE_CONF = 1, so tie CS to VDDIO) | Pin table, p. 30 |
| Required init | Write **DEVICE_CONF = 1** in CTRL9_XL (`0x18`, bit 1; default `0xE0` → write `0xE2`). Leave I2C_disable = 0 in CTRL4_C (`0x13`) | Init procedure, p. 30 |
| INT1 / INT2 | INT1: leave unconnected or pulled down at power-on, never pulled up. INT2: no external pull-up | Init procedure, p. 30 |
| WHO_AM_I | Register `0x0F`, fixed at **`0x6B`** | §11.11 |
| CTRL1_XL (`0x10`) | ODR in bits 7:4 (`0001` 12.5 Hz … `0111` 833 Hz; `0000` power-down). FS in bits 3:2: `00` ±0.5 g, `01` ±3 g, **`10` ±1 g**, `11` ±2 g. Bit 1 LPF2_XL_EN. Bit 0 must be 0 | §11.12 |
| CTRL3_C (`0x12`) | BDU bit 6 (set it so LSB/MSB pairs match), IF_INC bit 2 (auto-increment, default 1), SW_RESET bit 0, BOOT bit 7 | §11.13 |
| Outputs | OUTX_L/H_A `0x28/0x29`, OUTY_L/H_A `0x2A/0x2B` (16-bit two's complement). STATUS_REG `0x1E` | Register map |
| Temperature | OUT_TEMP_L/H `0x20/0x21`: 256 LSB/°C, 0 LSB at 25 °C (typ.), ±15 °C offset (one-point cal improves it), 52 Hz | Table 4 |

Notes for this project:
- **Full scale:** ±0.5 g has the finest resolution but only covers tilt up to 30° (asin 0.5). Use **±1 g** so the full 0–90° range fits (0.031 mg/LSB ≈ 0.002° per LSB near level).
- The temperature channel's absolute offset doesn't matter for the drift fit: we only need its *changes*, which are 256 LSB/°C.
- Check the STEVAL-MKI209V1K schematic for any pull-ups or straps already fitted on the adapter before adding our own.

## u-blox ZED-F9P moving-base application note (UBX-19009093 R03)

Background reference. We're not using the F9P, but the antenna guidance applies to any dual-antenna heading system.

- Heading antennas should be **identical, on identical ground planes, and in the same plane/orientation** (§2.1).
- **Helix antennas need no ground plane.** Patch antennas on short baselines need a uniform ground plane (10 cm circular is best), or the phase-center offset adds error (§2.1.1).
- Mount the antennas **above surrounding structures** to avoid multipath and obscuration (§2.1.2).
- A moving base on the F9P runs at 5 Hz (§2.3.2). This is why we use the UM982 instead.

## M5Stack CoreS3 SE (from M5Stack docs; no PDF)

- ESP32-S3, dual-core 240 MHz, 16 MB flash, 8 MB PSRAM, 2.0" 320×240 capacitive touch IPS.
- **No camera, proximity sensor, IMU (BMI270) or magnetometer (BMM150)**, unlike the CoreS3. CoreS3 library code for those parts doesn't apply.
- Grove output current: 5 V / 680 mA on USB power; 4.2 V / 940 mA on battery.
- Internal I2C addresses in use: AXP2101 0x34, AW88298 0x36, FT6336U 0x38, ES7210 0x40, BM8563 0x51, AW9523 0x58.
